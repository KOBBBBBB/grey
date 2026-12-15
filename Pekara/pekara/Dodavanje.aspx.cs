using System;
using System.IO;
using System.Web.UI;

namespace pekara
{
    public partial class Dodavanje : Page
    {
        protected void Page_Load(object sender, EventArgs e)
        {
        }

        protected void Button1_Click(object sender, EventArgs e)
        {
            string sifra = Ocisti(txtSifra.Text);
            string naziv = Ocisti(txtNaziv.Text);
            string vrsta = Ocisti(txtVrsta.Text);
            string pekar = Ocisti(txtPekar.Text);

            // provera unosa
            if (sifra == "" || naziv == "" || vrsta == "" || pekar == "")
            {
                lblPoruka.Text = "Popunite sva polja.";
                return;
            }
            if (!fuSlika.HasFile)
            {
                lblPoruka.Text = "Izaberite sliku artikla.";
                return;
            }

            string ekstenzija = Path.GetExtension(fuSlika.FileName).ToLower();
            if (ekstenzija != ".jpg" && ekstenzija != ".jpeg" && ekstenzija != ".png" && ekstenzija != ".gif")
            {
                lblPoruka.Text = "Dozvoljeni formati slike su jpg, jpeg, png i gif.";
                return;
            }

            if (Artikal.SifraPostoji(sifra))
            {
                lblPoruka.Text = "Artikal sa šifrom " + sifra + " već postoji.";
                return;
            }

            // slika se cuva u folderu Slike unutar projekta
            string imeSlike = Path.GetFileName(fuSlika.FileName);
            string putanjaSlike = Server.MapPath("~/Slike/" + imeSlike);
            if (File.Exists(putanjaSlike))
            {
                // ako slika sa tim imenom vec postoji, dodaje se vreme da se ne pregazi
                imeSlike = DateTime.Now.Ticks + "_" + imeSlike;
                putanjaSlike = Server.MapPath("~/Slike/" + imeSlike);
            }
            fuSlika.SaveAs(putanjaSlike);

            // upis novog artikla u pekara.txt (StreamWriter)
            Artikal artikal = new Artikal();
            artikal.Sifra = sifra;
            artikal.Naziv = naziv;
            artikal.Vrsta = vrsta;
            artikal.Pekar = pekar;
            artikal.PutanjaSlike = "Slike/" + imeSlike;
            Artikal.Dodaj(artikal);

            lblPoruka.Text = "Artikal je uspešno dodat.";
            txtSifra.Text = "";
            txtNaziv.Text = "";
            txtVrsta.Text = "";
            txtPekar.Text = "";
        }

        // znak | i novi red bi pokvarili format pekara.txt pa se zamenjuju
        private string Ocisti(string tekst)
        {
            return tekst.Replace('|', '/').Replace('\r', ' ').Replace('\n', ' ').Trim();
        }
    }
}
