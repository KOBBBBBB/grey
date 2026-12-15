using System;
using System.Data;
using System.IO;

public partial class Pretraga : System.Web.UI.Page
{
    protected void Page_Load(object sender, EventArgs e)
    {
        if (!IsPostBack)
            Prikazi();
    }

    protected void btnPretrazi_Click(object sender, EventArgs e)
    {
        Prikazi();
    }

    private void Prikazi()
    {
        int polje = int.Parse(ddlPolje.SelectedValue);
        DataTable rezultat = UcitajArtikle(polje, txtPretraga.Text);

        gvRezultati.DataSource = rezultat;
        gvRezultati.DataBind();
        lblBroj.Text = "Pronađeno artikala: " + rezultat.Rows.Count;
    }

    // Cita pekara.txt (StreamReader) i vraca artikle koji zadovoljavaju pretragu.
    // polje: 0 = sifra, 1 = naziv, 2 = vrsta, 3 = pekar, -1 = sva polja; prazan tekst = svi artikli
    private DataTable UcitajArtikle(int polje, string tekst)
    {
        DataTable tabela = new DataTable();
        tabela.Columns.Add("Sifra");
        tabela.Columns.Add("Naziv");
        tabela.Columns.Add("Vrsta");
        tabela.Columns.Add("Pekar");
        tabela.Columns.Add("Slika");

        string putanja = Server.MapPath("~/App_Data/pekara.txt");
        if (!File.Exists(putanja))
            return tabela;

        tekst = tekst.Trim().ToLower();

        using (StreamReader citac = new StreamReader(putanja))
        {
            string linija;
            while ((linija = citac.ReadLine()) != null)
            {
                string[] d = linija.Split('|');
                if (d.Length != 5)
                    continue;               // preskoci prazne i neispravne redove

                bool pogodak = tekst == "";
                if (!pogodak && polje >= 0 && polje <= 3)
                    pogodak = d[polje].ToLower().Contains(tekst);
                else if (!pogodak)
                    pogodak = d[0].ToLower().Contains(tekst) || d[1].ToLower().Contains(tekst)
                           || d[2].ToLower().Contains(tekst) || d[3].ToLower().Contains(tekst);

                if (pogodak)
                    tabela.Rows.Add(d[0].Trim(), d[1].Trim(), d[2].Trim(), d[3].Trim(), d[4].Trim());
            }
        }
        return tabela;
    }
}
