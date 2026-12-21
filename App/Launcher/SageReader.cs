// Optional local reader. Never receives a query, file path or connection string from the browser.
using System;
using System.Collections.Generic;
using System.Data.Odbc;
using System.Globalization;
using System.Text;
using System.Windows.Forms;
using Microsoft.Win32;

class SageReader {
    static readonly string[] Ledgers={"Accounts","Customers","Vendors","Employees","Inventory","Project"};
    static readonly string[] Tables={"tAccount","tCustomr","tVendor","tEmp","tInvent","tProject"};
    const string Party="sName sCntcName sStreet1 sStreet2 sCity sProvState sCountry sPostalZip sPhone1 sPhone2 sFax sEmail|sEmailAddr sWebSite|sWebAddr";
    static readonly string[] Fields={"lId|Idd|lAcctNum sName cFunc",Party,Party,
       "sName sStreet1 sStreet2 sCity sProvState sPostalZip sPhone1 sPhone2 - - dtHire - nPayPeriod",
       "sPartCode sName bService sStockUnit","sName dtStart"};
    static readonly int[] Required={3,1,1,1,3,2};

    static List<string> Sources(){
        var found=new List<string>();
        foreach(var root in new[]{Registry.CurrentUser,Registry.LocalMachine}){
            using(var ds=root.OpenSubKey(@"Software\ODBC\ODBC.INI\ODBC Data Sources")){
                if(ds==null)continue;
                foreach(string name in ds.GetValueNames()){
                    if(!(name.StartsWith("Sage 50",StringComparison.OrdinalIgnoreCase)||name.StartsWith("Simply Accounting",StringComparison.OrdinalIgnoreCase)))continue;
                    if(name.IndexOfAny(new[]{';','\\','/','\n','\r','{','}'})>=0)continue;
                    string driver=Convert.ToString(ds.GetValue(name));
                    if(driver.IndexOf("MySQL",StringComparison.OrdinalIgnoreCase)<0)continue;
                    using(var key=root.OpenSubKey(@"Software\ODBC\ODBC.INI\"+name)){
                        if(key==null)continue;
                        string host=Convert.ToString(key.GetValue("SERVER")).ToLowerInvariant();
                        if(host!="localhost"&&host!="127.0.0.1"&&host!="::1")continue;
                        if(!found.Contains(name))found.Add(name);
                    }
                }
            }
        }
        return found;
    }
    static string Quote(string t){return "\""+t.Replace("\"","\"\"")+"\"";}
    static string Row(int i,string[] cells){
        if(i==4)cells[2]=(cells[2]=="1"||cells[2]=="-1"||cells[2].ToLowerInvariant()=="true")?"Service":"Inventory";
        return string.Join(",",Array.ConvertAll(cells,Quote));
    }
    static string Extract(OdbcConnection db,int i){
        string source=" FROM "+Tables[i];
        var columns=new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        using(var cmd=new OdbcCommand("SELECT *"+source+" WHERE 1=0",db)){
            cmd.CommandTimeout=8;
            using(var r=cmd.ExecuteReader())for(int j=0;j<r.FieldCount;j++)columns.Add(r.GetName(j));
        }
        var fields=new List<string>();
        foreach(string group in Fields[i].Split(' ')){
            string match="NULL";
            foreach(string allowed in group.Split('|'))if(allowed!="-"&&columns.Contains(allowed)){match=allowed;break;}
            if(match=="NULL"&&fields.Count<Required[i])throw new InvalidOperationException();
            fields.Add(match);
        }
        var csv=new StringBuilder("20001,1,"+Ledgers[i]+"\n");
        using(var cmd=new OdbcCommand("SELECT "+string.Join(",",fields)+source+" LIMIT 25001",db)){
            cmd.CommandTimeout=15;
            using(var r=cmd.ExecuteReader()){
                int count=0;
                while(r.Read()){
                    if(++count>25000||csv.Length>5000000)throw new InvalidOperationException();
                    var values=new string[r.FieldCount];
                    for(int j=0;j<values.Length;j++){
                        object value=r.GetValue(j);
                        values[j]=value is DateTime?((DateTime)value).ToString("yyyy-MM-dd",CultureInfo.InvariantCulture):Convert.ToString(value,CultureInfo.InvariantCulture).Trim();
                    }
                    csv.AppendLine(Row(i,values));
                }
                if(count==0)return "";
            }
        }
        return csv.ToString();
    }
    static void Send(string name,string value){
        Console.WriteLine(name+" "+Convert.ToBase64String(Encoding.UTF8.GetBytes(value)));
    }
    [STAThread] static int Main(string[] args){
        try {
            if(args.Length==1&&args[0]=="--self-test"){
                if(Row(4,new[]{"A","Bike, tire","0","pair"})!="\"A\",\"Bike, tire\",\"Inventory\",\"pair\"")return 4;
                Send("Customers","20001,1,Customers\n\"Birch, Bell\",Mira\n");return 0;
            }
            var list=Sources();
            if(list.Count==0)return 2;
            if(args.Length!=0)return 3;
            Application.EnableVisualStyles();
            using(var window=new Form{Text="Alder · Read Sage 50 lists",Width=520,Height=355,StartPosition=FormStartPosition.CenterScreen,MaximizeBox=false,MinimizeBox=false,FormBorderStyle=FormBorderStyle.FixedDialog}){
                var hint=new Label{Left=20,Top=16,Width=460,Height=54,Text="Use only an authorized, read-only account for a fictional local company. Select a configured Sage 50 data source. The login stays in this reader."};
                var ds=new ComboBox{Left=20,Top=72,Width=460,DropDownStyle=ComboBoxStyle.DropDownList};
                ds.Items.AddRange(list.ToArray());
                var name=new TextBox{Left=155,Top=117,Width=325};
                var pass=new TextBox{Left=155,Top=155,Width=325,UseSystemPasswordChar=true};
                var ok=new Button{Left=316,Top=248,Width=164,Height=36,Text="Read selected lists",DialogResult=DialogResult.OK};
                var cancel=new Button{Left=195,Top=248,Width=110,Height=36,Text="Cancel",DialogResult=DialogResult.Cancel};
                window.Controls.AddRange(new Control[]{hint,ds,new Label{Left=20,Top=120,Text="Read-only user"},name,new Label{Left=20,Top=158,Text="Password"},pass,new Label{Left=20,Top=197,Width=460,Height=46,Text="Reads account, contact, employee, item and project lists only. Close other Sage activity before continuing."},ok,cancel});
                window.CancelButton=cancel;
                if(window.ShowDialog()!=DialogResult.OK||ds.SelectedIndex<0||string.IsNullOrWhiteSpace(name.Text))return 3;
                var cs=new OdbcConnectionStringBuilder();
                cs.Dsn=list[ds.SelectedIndex];cs["UID"]=name.Text;cs["PWD"]=pass.Text;
                pass.Clear();
                using(var db=new OdbcConnection(cs.ConnectionString)){
                    cs.Clear();db.Open();
                    var skipped=new List<string>();
                    for(int i=0;i<Tables.Length;i++){
                        try{
                            string csv=Extract(db,i);
                            if(csv.Length>0)Send(Ledgers[i],csv);else skipped.Add(Ledgers[i]+" (empty)");
                        }catch(Exception){skipped.Add(Ledgers[i]+" (unavailable)");}
                    }
                    Send("Status","Lists only. Check names, dates, account classes, currencies and optional fields against the source. No balances, tax setup or wages read."+(skipped.Count>0?" Skipped: "+string.Join(", ",skipped):""));
                }
            }
            return 0;
        }catch(Exception){return 1;}
    }
}

