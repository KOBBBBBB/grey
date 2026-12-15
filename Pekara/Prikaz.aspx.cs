using System;
using System.Web.UI.WebControls;

public partial class Prikaz : System.Web.UI.Page
{
    protected void Page_Load(object sender, EventArgs e)
    {
        if (!IsPostBack) BindGrid();
    }

    private void BindGrid()
    {
        gvArtikli.DataSource = PekaraRepo.GetAll();
        gvArtikli.DataBind();
    }

    protected void gvArtikli_PageIndexChanging(object sender, GridViewPageEventArgs e)
    {
        gvArtikli.PageIndex = e.NewPageIndex;
        BindGrid();
    }
}
