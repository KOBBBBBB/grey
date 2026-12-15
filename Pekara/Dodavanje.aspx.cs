using System;
using System.IO;

public partial class Dodavanje : System.Web.UI.Page
{
    private static readonly string[] DozvoljeneEkstenzije = { ".jpg", ".jpeg", ".png", ".gif" };
    private const int MaxVelicinaBajtova = 4 * 1024 * 1024; // 4 MB

    protected void btnDodaj_Click(object sender, EventArgs e)
    {
        if (!Page.IsValid) return;

        string sifra = txtSifra.Text.Trim();

        if (PekaraRepo.SifraPostoji(sifra))
        {
            Greska("Artikal sa šifrom '" + sifra + "' već postoji.");
            return;
        }

        if (!fuSlika.HasFile)
        {
            Greska("Izaberite sliku.");
            return;
        }

        string ekstenzija = Path.GetExtension(fuSlika.FileName).ToLowerInvariant();
        if (Array.IndexOf(DozvoljeneEkstenzije, ekstenzija) < 0)
        {
            Greska("Dozvoljeni formati slike su: jpg, jpeg, png, gif.");
            return;
        }
        if (fuSlika.PostedFile.ContentLength > MaxVelicinaBajtova)
        {
            Greska("Slika je prevelika (maksimum 4 MB).");
            return;
        }

        // slika se cuva u folderu Slike unutar projekta; ime se pravi od sifre (sifra je vec validirana)
        string folder = Server.MapPath("~/Slike");
        Directory.CreateDirectory(folder);

        string imeFajla = sifra + ekstenzija;
        string putanja = Path.Combine(folder, imeFajla);
        int i = 1;
        while (File.Exists(putanja))
        {
            imeFajla = sifra + "_" + i++ + ekstenzija;
            putanja = Path.Combine(folder, imeFajla);
        }

        fuSlika.SaveAs(putanja);

        var artikal = new Artikal
        {
            Sifra = sifra,
            Naziv = txtNaziv.Text,
            Vrsta = ddlVrsta.SelectedValue,
            Pekar = txtPekar.Text,
            PutanjaSlike = "Slike/" + imeFajla
        };

        if (!PekaraRepo.Add(artikal))
        {
            File.Delete(putanja); // sifru je u medjuvremenu neko dodao
            Greska("Artikal sa šifrom '" + sifra + "' već postoji.");
            return;
        }

        lblPoruka.CssClass = "msg-ok";
        lblPoruka.Text = "Artikal '" + Server.HtmlEncode(artikal.Naziv) + "' je uspešno dodat.";

        txtSifra.Text = txtNaziv.Text = txtPekar.Text = "";
        ddlVrsta.SelectedIndex = 0;
    }

    private void Greska(string poruka)
    {
        lblPoruka.CssClass = "msg-err";
        lblPoruka.Text = Server.HtmlEncode(poruka);
    }
}
