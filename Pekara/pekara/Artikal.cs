using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Web;

namespace pekara
{
    public class Artikal
    {
        // 5 propertija, po jedan za svako polje u pekara.txt
        public string Sifra { get; set; }
        public string Naziv { get; set; }
        public string Vrsta { get; set; }
        public string Pekar { get; set; }
        public string PutanjaSlike { get; set; }

        // default konstruktor
        public Artikal() { }

        // konstruktor na osnovu linije iz txt: Sifra|Naziv|Vrsta|Pekar|PutanjaSlike
        public Artikal(string line)
        {
            string[] podaci = line.Split('|');
            Sifra = podaci[0].Trim();
            Naziv = podaci[1].Trim();
            Vrsta = podaci[2].Trim();
            Pekar = podaci[3].Trim();
            PutanjaSlike = podaci[4].Trim();
        }

        // artikal se u fajl upisuje kao jedna linija
        public override string ToString()
        {
            return Sifra + "|" + Naziv + "|" + Vrsta + "|" + Pekar + "|" + PutanjaSlike;
        }

        private static string PutanjaFajla()
        {
            return HttpContext.Current.Server.MapPath("~/pekara.txt");
        }

        // metoda koja cita pekara.txt i pravi listu za grid view
        public static List<Artikal> PreuzmiSve()
        {
            List<Artikal> artikli = new List<Artikal>();
            string putanja = PutanjaFajla();

            if (!File.Exists(putanja))
                return artikli;

            using (StreamReader sr = new StreamReader(putanja))
            {
                string line;
                while ((line = sr.ReadLine()) != null)
                {
                    // preskacu se prazne i neispravne linije
                    if (line.Split('|').Length == 5)
                        artikli.Add(new Artikal(line));
                }
            }
            return artikli;
        }

        // metoda za pretragu: uneti tekst se sadrzi u odgovarajucem polju
        public static List<Artikal> Pretrazi(string sifra, string naziv, string vrsta, string pekar)
        {
            return PreuzmiSve().Where(a =>
                Sadrzi(a.Sifra, sifra) &&
                Sadrzi(a.Naziv, naziv) &&
                Sadrzi(a.Vrsta, vrsta) &&
                Sadrzi(a.Pekar, pekar)).ToList();
        }

        private static bool Sadrzi(string tekst, string uzorak)
        {
            if (string.IsNullOrWhiteSpace(uzorak)) return true;
            return tekst.IndexOf(uzorak.Trim(), StringComparison.CurrentCultureIgnoreCase) >= 0;
        }

        public static bool SifraPostoji(string sifra)
        {
            return PreuzmiSve().Any(a => string.Equals(a.Sifra, sifra.Trim(), StringComparison.OrdinalIgnoreCase));
        }

        // metoda koja dopisuje novi artikal na kraj pekara.txt
        public static void Dodaj(Artikal artikal)
        {
            string putanja = PutanjaFajla();

            // ako fajl ne zavrsava novim redom, prvo se predje u novi red
            bool noviRed = false;
            if (File.Exists(putanja))
            {
                string sadrzaj = File.ReadAllText(putanja);
                noviRed = sadrzaj.Length > 0 && !sadrzaj.EndsWith("\n");
            }

            // true = dopisivanje na kraj fajla
            using (StreamWriter sw = new StreamWriter(putanja, true))
            {
                if (noviRed)
                    sw.WriteLine();
                sw.WriteLine(artikal.ToString());
            }
        }
    }
}
