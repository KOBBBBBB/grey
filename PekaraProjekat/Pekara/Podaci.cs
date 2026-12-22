using System.Data;
using System.IO;
using System.Web;

namespace Pekara
{
    public class Podaci
    {
        public static DataTable Ucitaj()
        {
            DataTable t = new DataTable();
            t.Columns.Add("Sifra");
            t.Columns.Add("Naziv");
            t.Columns.Add("Vrsta");
            t.Columns.Add("Pekar");
            t.Columns.Add("Slika");

            string fajl = HttpContext.Current.Server.MapPath("~/pekara.txt");
            foreach (string red in File.ReadAllLines(fajl))
            {
                if (red != "")
                    t.Rows.Add(red.Split('|'));
            }
            return t;
        }
    }
}
