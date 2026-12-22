using System;
using System.IO;

namespace Pekara
{
    public partial class Dodavanje : System.Web.UI.Page
    {
        protected void btnDodaj_Click(object sender, EventArgs e)
        {
            if (txtSifra.Text == "" || txtNaziv.Text == "" || txtVrsta.Text == "" ||
                txtPekar.Text == "" || !fuSlika.HasFile)
            {
                lblPoruka.Text = "Popunite sva polja.";
                return;
            }

            string ime = Path.GetFileName(fuSlika.FileName);
            fuSlika.SaveAs(Server.MapPath("~/Slike/" + ime));

            string red = txtSifra.Text + "|" + txtNaziv.Text + "|" + txtVrsta.Text + "|" +
                         txtPekar.Text + "|~/Slike/" + ime;
            File.AppendAllText(Server.MapPath("~/pekara.txt"), red + Environment.NewLine);

            lblPoruka.Text = "Artikal je dodat.";
        }
    }
}
