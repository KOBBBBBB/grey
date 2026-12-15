<%@ Page Language="C#" %>
<%@ Import Namespace="System.IO" %>
<%@ Import Namespace="System.Data" %>
<script runat="server">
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
</script>
<!DOCTYPE html>
<html>
<head runat="server">
    <meta charset="utf-8" />
    <title>Pekara - Pretraga</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px 40px; background: #fdf6ec; }
        .meni a { margin-right: 18px; font-weight: bold; color: #8a4b1f; text-decoration: none; }
        .tabela { border-collapse: collapse; background: white; }
        .tabela th { background: #c98a4b; color: white; }
        .tabela th, .tabela td { border: 1px solid #ddd; padding: 8px; }
        .tabela img { width: 90px; }
        .greska { color: red; }
        .ok { color: green; }
    </style>
</head>
<body>
    <form id="form1" runat="server">
        <h1>Pekara</h1>
        <div class="meni">
            <a href="Prikaz.aspx">Prikaz</a>
            <a href="Pretraga.aspx">Pretraga</a>
            <a href="Dodavanje.aspx">Dodavanje artikla</a>
        </div>
        <h2>Pretraga artikala</h2>
        <asp:TextBox ID="txtPretraga" runat="server" />
        <asp:DropDownList ID="ddlPolje" runat="server">
            <asp:ListItem Value="-1" Text="Sva polja" />
            <asp:ListItem Value="0" Text="Šifra proizvoda" />
            <asp:ListItem Value="1" Text="Naziv artikla" />
            <asp:ListItem Value="2" Text="Vrsta artikla" />
            <asp:ListItem Value="3" Text="Pekar" />
        </asp:DropDownList>
        <asp:Button ID="btnPretrazi" runat="server" Text="Pretraži" OnClick="btnPretrazi_Click" />
        <p><asp:Label ID="lblBroj" runat="server" /></p>
        <asp:GridView ID="gvRezultati" runat="server" AutoGenerateColumns="false" CssClass="tabela"
            EmptyDataText="Nijedan artikal ne odgovara pretrazi.">
            <Columns>
                <asp:BoundField DataField="Sifra" HeaderText="Šifra proizvoda" />
                <asp:BoundField DataField="Naziv" HeaderText="Naziv artikla" />
                <asp:BoundField DataField="Vrsta" HeaderText="Vrsta artikla" />
                <asp:BoundField DataField="Pekar" HeaderText="Pekar" />
                <asp:ImageField DataImageUrlField="Slika" HeaderText="Slika" />
            </Columns>
        </asp:GridView>
    </form>
</body>
</html>
