using System;
using System.Web.UI;

namespace pekara
{
    public partial class _Default : Page
    {
        protected void Page_Load(object sender, EventArgs e)
        {
            GridView1.DataSource = Artikal.PreuzmiSve();
            GridView1.DataBind();
        }
    }
}
