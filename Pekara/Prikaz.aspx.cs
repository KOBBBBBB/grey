using System;
using System.Data;
using System.IO;

public partial class Prikaz : System.Web.UI.Page
{
    protected void Page_Load(object sender, EventArgs e)
    {
        DataTable tabela = new DataTable();
        tabela.Columns.Add("Sifra");
        tabela.Columns.Add("Naziv");
        tabela.Columns.Add("Vrsta");
        tabela.Columns.Add("Pekar");
        tabela.Columns.Add("Slika");

        // citanje pekara.txt red po red
        StreamReader sr = new StreamReader(Server.MapPath("~/App_Data/pekara.txt"));
        string linija;
        while ((linija = sr.ReadLine()) != null)
        {
            string[] delovi = linija.Split('|');
            if (delovi.Length == 5)
                tabela.Rows.Add(delovi[0], delovi[1], delovi[2], delovi[3], delovi[4]);
        }
        sr.Close();

        gvArtikli.DataSource = tabela;
        gvArtikli.DataBind();
    }
}
