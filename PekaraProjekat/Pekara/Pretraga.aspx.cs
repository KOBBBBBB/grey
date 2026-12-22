using System;
using System.Data;

namespace Pekara
{
    public partial class Pretraga : System.Web.UI.Page
    {
        protected void btnTrazi_Click(object sender, EventArgs e)
        {
            DataTable t = Podaci.Ucitaj();
            DataTable rezultat = t.Clone();

            foreach (DataRow r in t.Rows)
            {
                if (r["Naziv"].ToString().ToLower().Contains(txtPretraga.Text.ToLower()))
                    rezultat.ImportRow(r);
            }

            GridView1.DataSource = rezultat;
            GridView1.DataBind();
        }
    }
}
