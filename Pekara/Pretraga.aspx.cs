using System;
using System.Web.UI.WebControls;

public partial class Pretraga : System.Web.UI.Page
{
    protected void Page_Load(object sender, EventArgs e)
    {
        // pri prvom ucitavanju prikazi sve artikle
        if (!IsPostBack) BindGrid();
    }

    private void BindGrid()
    {
        var rezultat = PekaraRepo.Search(ddlPolje.SelectedValue, txtUpit.Text);
        gvRezultati.DataSource = rezultat;
        gvRezultati.DataBind();
        lblRezultat.Text = "Pronađeno artikala: " + rezultat.Count;
    }

    protected void btnTrazi_Click(object sender, EventArgs e)
    {
        gvRezultati.PageIndex = 0;
        BindGrid();
    }

    protected void gvRezultati_PageIndexChanging(object sender, GridViewPageEventArgs e)
    {
        gvRezultati.PageIndex = e.NewPageIndex;
        BindGrid();
    }
}
