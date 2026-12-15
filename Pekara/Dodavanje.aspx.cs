using System;
using System.IO;

public partial class Dodavanje : System.Web.UI.Page
{
    protected void Page_Load(object sender, EventArgs e)
    {
    }

    protected void btnDodaj_Click(object sender, EventArgs e)
    {
        if (txtSifra.Text == "" || txtNaziv.Text == "" || txtVrsta.Text == "" || txtPekar.Text == "" || !fuSlika.HasFile)
        {
            lblPoruka.Text = "Popunite sva polja i izaberite sliku.";
            return;
        }

        // slika se cuva u folderu Slike unutar projekta
        string imeSlike = Path.GetFileName(fuSlika.FileName);
        fuSlika.SaveAs(Server.MapPath("~/Slike/" + imeSlike));

        // novi red se dopisuje na kraj pekara.txt (true = append)
        StreamWriter sw = new StreamWriter(Server.MapPath("~/App_Data/pekara.txt"), true);
        sw.WriteLine(txtSifra.Text + "|" + txtNaziv.Text + "|" + txtVrsta.Text + "|" + txtPekar.Text + "|Slike/" + imeSlike);
        sw.Close();

        lblPoruka.Text = "Artikal je dodat.";
        txtSifra.Text = "";
        txtNaziv.Text = "";
        txtVrsta.Text = "";
        txtPekar.Text = "";
    }
}
