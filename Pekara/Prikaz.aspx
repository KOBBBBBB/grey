<%@ Page Language="C#" %>
<%@ Import Namespace="System.IO" %>
<%@ Import Namespace="System.Data" %>
<script runat="server">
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
</script>
<!DOCTYPE html>
<html>
<head runat="server">
    <meta charset="utf-8" />
    <title>Pekara - Prikaz</title>
</head>
<body>
    <form id="form1" runat="server">
        <h1>Pekara</h1>
        <a href="Prikaz.aspx">Prikaz</a> | <a href="Pretraga.aspx">Pretraga</a> | <a href="Dodavanje.aspx">Dodavanje artikla</a>
        <h2>Prikaz</h2>
        <asp:GridView ID="gvArtikli" runat="server" AutoGenerateColumns="false" CellPadding="6">
            <Columns>
            <asp:BoundField DataField="Sifra" HeaderText="Šifra proizvoda" />
            <asp:BoundField DataField="Naziv" HeaderText="Naziv artikla" />
            <asp:BoundField DataField="Vrsta" HeaderText="Vrsta artikla" />
            <asp:BoundField DataField="Pekar" HeaderText="Pekar" />
            <asp:ImageField DataImageUrlField="Slika" HeaderText="Slika" ControlStyle-Width="80px" />
            </Columns>
        </asp:GridView>
    </form>
</body>
</html>
