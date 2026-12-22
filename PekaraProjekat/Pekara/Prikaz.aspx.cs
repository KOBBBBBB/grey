using System;

namespace Pekara
{
    public partial class Prikaz : System.Web.UI.Page
    {
        protected void Page_Load(object sender, EventArgs e)
        {
            GridView1.DataSource = Podaci.Ucitaj();
            GridView1.DataBind();
        }
    }
}
