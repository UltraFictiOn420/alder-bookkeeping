// Headless UI check in a disposable build. Open the browser separately using Playwright.
using System;
using System.Windows.Forms;
using System.Drawing;
using System.IO;
using System.Threading;
using System.Linq;
using System.Diagnostics;

internal static class TestApplication {
    internal static bool reached;
    [STAThread]
    public static int Main(){
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        var window=new AlderBooks.ControlWindow();
        window.ShowInTaskbar=false;window.Opacity=0;
        var timer=new System.Windows.Forms.Timer();
        var watch=Stopwatch.StartNew();
        bool requested=false;
        timer.Interval=300;
        timer.Tick+=delegate {
            var open=window.Controls.OfType<Button>().First(x=>x.Text=="Open books");
            if(open.Enabled && !reached) {
                reached=true;
                using(var view=new Bitmap(window.Width,window.Height)){
                    window.DrawToBitmap(view,new Rectangle(Point.Empty,view.Size));
                    view.Save(Environment.GetEnvironmentVariable("QA_SHOT"),System.Drawing.Imaging.ImageFormat.Png);
                }
            }
            if(!requested && (File.Exists("finish-test")||watch.ElapsedMilliseconds>135000)){
                requested=true;
                window.Controls.OfType<Button>().First(x=>x.Text.Contains("exit")).PerformClick();
            }
        };
        timer.Start();Application.Run(window);
        return reached && requested ? 0 : 8;
    }
}

