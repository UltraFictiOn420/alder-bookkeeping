// AGPL-3.0-or-later. Reads a single public CRA guide on request using Windows TLS.
using System;
using System.IO;
using System.Net;

internal static class RateReader {
    static int Main(string[] args) {
        try {
            if(args.Length!=1)return 2;
            Uri uri=new Uri(args[0],UriKind.Absolute);
            if(uri.Scheme!="https" || uri.Host!="www.canada.ca" || !uri.IsDefaultPort || uri.UserInfo.Length!=0 ||
                uri.Query.Length!=0 || uri.Fragment.Length!=0 || !uri.AbsolutePath.StartsWith("/en/revenue-agency/services/forms-publications/payroll/",StringComparison.Ordinal)
                || !uri.AbsolutePath.Contains("t4127") || !uri.AbsolutePath.EndsWith(".html",StringComparison.Ordinal))return 3;
            ServicePointManager.SecurityProtocol=SecurityProtocolType.Tls12;
            var req=(HttpWebRequest)WebRequest.Create(uri);
            req.Method="GET"; req.AllowAutoRedirect=false; req.UseDefaultCredentials=false;
            req.UserAgent="Alder-Bookkeeping/0.3 (public T4127 update)";
            req.AutomaticDecompression=DecompressionMethods.GZip|DecompressionMethods.Deflate;
            req.Timeout=13000;req.ReadWriteTimeout=13000;
            using(var response=(HttpWebResponse)req.GetResponse()) {
                if(response.StatusCode!=HttpStatusCode.OK || response.ResponseUri!=uri || response.ContentLength>3000000)return 4;
                using(Stream source=response.GetResponseStream())
                using(Stream output=Console.OpenStandardOutput()) {
                    byte[] buf=new byte[8192]; int size=0,n;
                    while((n=source.Read(buf,0,buf.Length))>0) {
                        size+=n; if(size>3000000)return 5;
                        output.Write(buf,0,n);
                    }
                }
            }
            return 0;
        } catch(Exception){return 6;}
    }
}

