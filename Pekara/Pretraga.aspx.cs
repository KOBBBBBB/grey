using System;
using System.Data;
using System.IO;

public partial class Pretraga : System.Web.UI.Page
{
    protected void Page_Load(object sender, EventArgs e)
    {
    }

    protected void btnPretrazi_Click(object sender, EventArgs e)
    {
        DataTable tabela = new DataTable();
        tabela.Columns.Add("Sifra");
        tabela.Columns.Add("Naziv");
        tabela.Columns.Add("Vrsta");
        tabela.Columns.Add("Pekar");
        tabela.Columns.Add("Slika");

        string trazi = txtPretraga.Text.Trim().ToLower();

        StreamReader sr = new StreamReader(Server.MapPath("~/App_Data/pekara.txt"));
        string linija;
        while ((linija = sr.ReadLine()) != null)
        {
            string[] delovi = linija.Split('|');
            // artikal se prikazuje ako trazeni tekst postoji u sifri, nazivu, vrsti ili pekaru
            if (delovi.Length == 5 && linija.ToLower().Contains(trazi))
                tabela.Rows.Add(delovi[0], delovi[1], delovi[2], delovi[3], delovi[4]);
        }
        sr.Close();

        gvRezultati.DataSource = tabela;
        gvRezultati.DataBind();
    }
}
