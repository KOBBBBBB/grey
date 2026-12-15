using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using System.Web;

/// <summary>Jedan artikal iz pekara.txt.</summary>
public class Artikal
{
    public string Sifra { get; set; }
    public string Naziv { get; set; }
    public string Vrsta { get; set; }
    public string Pekar { get; set; }
    public string PutanjaSlike { get; set; }
}

/// <summary>
/// Citanje/pisanje App_Data/pekara.txt.
/// Format reda:  Sifra|Naziv|Vrsta|Pekar|PutanjaDoSlike
/// </summary>
public static class PekaraRepo
{
    private const char Separator = '|';
    private static readonly object FileLock = new object();
    private static readonly Encoding Utf8 = new UTF8Encoding(false);

    private static string FilePath
    {
        get { return HttpContext.Current.Server.MapPath("~/App_Data/pekara.txt"); }
    }

    public static List<Artikal> GetAll()
    {
        lock (FileLock)
        {
            var result = new List<Artikal>();
            if (!File.Exists(FilePath)) return result;

            foreach (string line in File.ReadAllLines(FilePath, Encoding.UTF8))
            {
                if (string.IsNullOrWhiteSpace(line)) continue;
                string[] p = line.Split(Separator);
                if (p.Length < 5) continue; // neispravan red preskacemo

                result.Add(new Artikal
                {
                    Sifra = p[0].Trim(),
                    Naziv = p[1].Trim(),
                    Vrsta = p[2].Trim(),
                    Pekar = p[3].Trim(),
                    PutanjaSlike = p[4].Trim()
                });
            }
            return result;
        }
    }

    public static bool SifraPostoji(string sifra)
    {
        return GetAll().Any(a => string.Equals(a.Sifra, sifra.Trim(), StringComparison.OrdinalIgnoreCase));
    }

    /// <summary>Dodaje artikal na kraj fajla. Vraca false ako sifra vec postoji.</summary>
    public static bool Add(Artikal a)
    {
        lock (FileLock)
        {
            if (SifraPostoji(a.Sifra)) return false;

            string line = string.Join(Separator.ToString(), new[]
            {
                Clean(a.Sifra), Clean(a.Naziv), Clean(a.Vrsta), Clean(a.Pekar), Clean(a.PutanjaSlike)
            });

            // ako fajl ne zavrsava novim redom, dodaj ga pre novog zapisa
            string prefix = "";
            if (File.Exists(FilePath))
            {
                string content = File.ReadAllText(FilePath, Encoding.UTF8);
                if (content.Length > 0 && !content.EndsWith("\n")) prefix = Environment.NewLine;
            }
            File.AppendAllText(FilePath, prefix + line + Environment.NewLine, Utf8);
            return true;
        }
    }

    /// <summary>Pretraga po jednom polju ("sifra","naziv","vrsta","pekar") ili po svim ("svi").</summary>
    public static List<Artikal> Search(string polje, string upit)
    {
        upit = (upit ?? "").Trim();
        IEnumerable<Artikal> all = GetAll();
        if (upit.Length == 0) return all.ToList();

        Func<string, bool> has = s => s != null && s.IndexOf(upit, StringComparison.CurrentCultureIgnoreCase) >= 0;

        switch (polje)
        {
            case "sifra": return all.Where(a => has(a.Sifra)).ToList();
            case "naziv": return all.Where(a => has(a.Naziv)).ToList();
            case "vrsta": return all.Where(a => has(a.Vrsta)).ToList();
            case "pekar": return all.Where(a => has(a.Pekar)).ToList();
            default:
                return all.Where(a => has(a.Sifra) || has(a.Naziv) || has(a.Vrsta) || has(a.Pekar)).ToList();
        }
    }

    // separator i novi redovi bi pokvarili format fajla
    private static string Clean(string s)
    {
        if (s == null) return "";
        return s.Replace(Separator, '/').Replace('\r', ' ').Replace('\n', ' ').Trim();
    }
}
