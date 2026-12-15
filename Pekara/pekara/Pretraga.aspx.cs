using System;
using System.Collections.Generic;
using System.Web.UI;

namespace pekara
{
    public partial class Pretraga : Page
    {
        protected void Page_Load(object sender, EventArgs e)
        {
        }

        protected void Button1_Click(object sender, EventArgs e)
        {
            // pozivam metodu za pretragu sa vrednostima iz textbox-ova
            List<Artikal> rezultat = Artikal.Pretrazi(txtSifra.Text, txtNaziv.Text, txtVrsta.Text, txtPekar.Text);

            GridView1.DataSource = rezultat;
            GridView1.DataBind();

            // obavestenje u labeli
            if (rezultat.Count == 0)
                lblPoruka.Text = "Nema artikala koji odgovaraju pretrazi.";
            else
                lblPoruka.Text = "Broj pronađenih artikala: " + rezultat.Count;
        }
    }
}
