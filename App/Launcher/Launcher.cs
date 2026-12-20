// Alder Books Portable. AGPL-3.0-or-later. Built for x64 Windows with the system .NET Framework compiler.
using System;
using System.Diagnostics;
using System.IO;
using System.Net;
using System.Text;
using System.Drawing;
using System.Windows.Forms;

namespace AlderBooks {
    internal static class Boot {
        internal static readonly string Root = AppDomain.CurrentDomain.BaseDirectory;
        internal static readonly string App = Path.Combine(Root, "App");
        internal static Process Start() {
            string exe = Path.Combine(App, "Runtime", "python.exe");
            if (!File.Exists(exe) || !File.Exists(Path.Combine(App,"portable.py")))
                throw new FileNotFoundException("Extract the complete Alder Portable folder before starting.");
            var options = new ProcessStartInfo {
                FileName=exe, WorkingDirectory=App, Arguments="-I -B -S -X utf8 portable.py",
                UseShellExecute=false, CreateNoWindow=true, RedirectStandardInput=true,
                RedirectStandardOutput=true, RedirectStandardError=true, StandardOutputEncoding=Encoding.UTF8,
                StandardErrorEncoding=Encoding.UTF8
            };
            // This is a private runtime. Never add a directory from a PC's Python installation.
            options.EnvironmentVariables.Remove("PYTHONHOME");
            options.EnvironmentVariables.Remove("PYTHONPATH");
            return Process.Start(options);
        }
        internal static string Address(string line) {
            if (line==null || !line.StartsWith("READY http://127.0.0.1:",StringComparison.Ordinal)) return null;
            Uri uri;
            if (!Uri.TryCreate(line.Substring(6),UriKind.Absolute,out uri) ||
                uri.Host!="127.0.0.1" || uri.Scheme!="http" || uri.UserInfo.Length!=0 ||
                uri.AbsolutePath!="/" || uri.Query.Length!=0 || uri.Fragment.Length!=0) return null;
            return uri.AbsoluteUri;
        }
        // Validate the same bundled process without opening any UI. Use a disposable extracted test copy.
        private static int Check() {
            using (var proc=Start()) {
                proc.BeginErrorReadLine();
                try {
                    string url=Address(proc.StandardOutput.ReadLine());
                    if (url==null) return 11;
                    using(var web=new WebClient()) {
                        web.Proxy=null;
                        if (!web.DownloadString(url).Contains("Alder Books")) return 12;
                    }
                    proc.StandardInput.WriteLine("BACKUP");
                    if (!proc.StandardOutput.ReadLine().StartsWith("BACKUP ")) return 13;
                    proc.StandardInput.WriteLine("STOP");
                    string done=proc.StandardOutput.ReadLine();
                    if(!proc.WaitForExit(30000) || done==null || !done.StartsWith("SAVED "))return 14;
                    return proc.ExitCode;
                } finally {
                    proc.StandardInput.Close();
                }
            }
        }
        [STAThread]
        static int Main(string[] args) {
            if (args.Length==1 && args[0]=="--check") {
                try {return Check();} catch {return 19;}
            }
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new ControlWindow());
            return 0;
        }
    }

    internal sealed class ControlWindow : Form {
        readonly Color pine=Color.FromArgb(16,59,53), accent=Color.FromArgb(8,108,89),
            muted=Color.FromArgb(74,99,91), sheet=Color.FromArgb(247,250,248);
        readonly Label status, body, address;
        readonly Button open, exit, save;
        Process engine;
        string url, problem;
        bool stopping, finished, copying, saved;

        Label Caption(Control parent, string text, int x,int y,int w,int h, float size,Color colour,bool bold) {
            var item=new Label {
                Text=text, AutoSize=false, AutoEllipsis=true, UseMnemonic=false,
                Location=new Point(x,y), Size=new Size(w,h), ForeColor=colour,
                Font=new Font("Segoe UI",size,bold?FontStyle.Bold:FontStyle.Regular),
                BackColor=Color.Transparent, TextAlign=ContentAlignment.MiddleLeft
            };
            parent.Controls.Add(item);
            return item;
        }
        Button ActionButton(string title, int x,int y,int w,bool primary) {
            var b=new Button {
                Text=title, Enabled=false, Size=new Size(w,42), Location=new Point(x,y),
                Font=new Font("Segoe UI",10,FontStyle.Bold), FlatStyle=FlatStyle.Flat,
                BackColor=primary?accent:Color.White, ForeColor=primary?Color.White:pine,
                Cursor=Cursors.Hand
            };
            b.FlatAppearance.BorderColor=primary?accent:Color.FromArgb(204,219,213);
            Controls.Add(b);
            return b;
        }
        internal ControlWindow() {
            SuspendLayout();
            Text="Alder Bookkeeping 0.3.2 Portable";
            Icon=Icon.ExtractAssociatedIcon(Application.ExecutablePath);
            ClientSize=new Size(510,365);
            BackColor=sheet;
            StartPosition=FormStartPosition.CenterScreen;
            FormBorderStyle=FormBorderStyle.FixedSingle;
            MaximizeBox=false;
            AutoScaleDimensions=new SizeF(96,96);
            AutoScaleMode=AutoScaleMode.Dpi;
            var top=new Panel { BackColor=pine,Location=new Point(0,0),Size=new Size(510,78) };
            Controls.Add(top);
            top.Controls.Add(new PictureBox {Image=Icon.ToBitmap(),SizeMode=PictureBoxSizeMode.Zoom,Location=new Point(25,19),Size=new Size(40,40)});
            Caption(top,"Alder Books",76,13,244,50,20,Color.White,true);
            Caption(top,"PORTABLE   /   0.3.2",350,18,152,42,10,Color.FromArgb(196,236,169),true);
            status=Caption(this,"Opening your books…",24,93,464,37,15,pine,true);
            body=Caption(this,"Checking your portable folder and verifying the database.",25,135,460,52,10.5f,muted,false);
            address=Caption(this,Path.Combine(Boot.Root,"Books"),25,192,460,35,9.5f,muted,false);
            var hint=new ToolTip();
            hint.SetToolTip(address,address.Text);
            open=ActionButton("Open books",25,245,130,true);
            save=ActionButton("Save copy…",164,245,133,false);
            exit=ActionButton("Back up && exit",306,245,178,false);
            Caption(this,"Wait for this window to close, then eject the drive in Windows.",25,304,464,40,9.5f,muted,false);
            open.Click+=(sender,e)=>OpenBrowser();
            save.Click+=(sender,e)=>SendBackup();
            exit.Click+=(sender,e)=>Close();
            FormClosing+=ClosingWindow;
            Shown+=(sender,e)=>StartService();
            ResumeLayout();
        }

        void StartService() {
            try {
                engine=Boot.Start();
                var reader=new System.Threading.Thread(ReadService) {IsBackground=true};
                reader.Start();
            } catch (Exception e) {
                problem=e.Message;
                Complete(1);
            }
        }
        void ReadService() {
            int code=-1;
            try {
                engine.BeginErrorReadLine();
                string line;
                while ((line=engine.StandardOutput.ReadLine())!=null) {
                    string notice=line;
                    BeginInvoke(new Action(delegate { Receive(notice); }));
                }
                engine.WaitForExit();
                code=engine.ExitCode;
            } catch (Exception) {}
            BeginInvoke(new Action(delegate {Complete(code);}));
        }
        void Receive(string line) {
            string local=Boot.Address(line);
            if (local!=null) {
                url=local;
                if (stopping) return;
                open.Enabled=save.Enabled=exit.Enabled=true;
                status.Text="Your portable books are open";
                body.Text="Use Alder in your browser. When done, sign out, close the tab and return here to back up and exit.";
                OpenBrowser();
            } else if (line.StartsWith("SAVED ")) saved=true;
            else if (line.StartsWith("ERROR ")) problem=line.Substring(6);
            else if (line.StartsWith("WARNING ")) {
                copying=false; save.Enabled=!stopping;
                MessageBox.Show(this,line.Substring(8),Text,MessageBoxButtons.OK,MessageBoxIcon.Warning);
            } else if (line.StartsWith("BACKUP ")) {
                copying=false;save.Enabled=!stopping;
                if (!stopping) SaveCopy(Path.GetFileName(line.Substring(7)));
            }
        }
        void OpenBrowser() {
            try {
                Process.Start(new ProcessStartInfo(url){UseShellExecute=true});
            } catch (Exception) {
                MessageBox.Show(this,"Open this local address in Edge or Chrome:\n"+url,Text);
            }
        }
        void SendBackup() {
            if (copying || stopping || finished) return;
            copying=true;save.Enabled=false;
            try { engine.StandardInput.WriteLine("BACKUP"); }
            catch (IOException) { copying=false; }
        }
        void SaveCopy(string name) {
            try {
                string source=Path.Combine(Boot.Root,"Backups",name);
                using(var picker=new SaveFileDialog()) {
                    picker.Title="Save a separate copy on another trusted drive";
                    picker.Filter="Alder database (*.sqlite3)|*.sqlite3";
                    picker.FileName=name;
                    picker.OverwritePrompt=true;
                    picker.RestoreDirectory=true;
                    if (picker.ShowDialog(this)!=DialogResult.OK) return;
                    // Never overwrite the database or an existing backup.
                    File.Copy(source,picker.FileName,false);
                    body.Text="Separate backup saved. Close your browser tab before using Back up & exit.";
                }
            } catch (Exception e) {
                MessageBox.Show(this,"Choose a new file name on writable storage.\n"+e.Message,Text,MessageBoxButtons.OK,MessageBoxIcon.Warning);
            }
        }
        void ClosingWindow(object sender,FormClosingEventArgs e) {
            if (finished || engine==null) return;
            e.Cancel=true;
            if(stopping) return;
            stopping=true;
            open.Enabled=save.Enabled=exit.Enabled=false;
            status.Text="Saving and closing…";
            body.Text="Leave the drive connected while Alder verifies the ledger and writes a backup.";
            try { engine.StandardInput.WriteLine("STOP");engine.StandardInput.Close(); }
            catch (IOException) {}
            catch (InvalidOperationException) {}
        }
        void Complete(int code) {
            finished=true;
            if(engine!=null)engine.Dispose();
            if (code!=0 || !saved) {
                string message=problem??"Alder stopped before it could confirm a backup. Keep the original drive and folders intact.";
                MessageBox.Show(this,message,Text,MessageBoxButtons.OK,MessageBoxIcon.Warning);
            }
            Close();
        }
    }
}

