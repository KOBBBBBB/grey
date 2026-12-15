<%@ Page Language="C#" %>
<%@ Import Namespace="System.IO" %>
<%@ Import Namespace="System.Data" %>
<script runat="server">
    protected void btnDodaj_Click(object sender, EventArgs e)
    {
        string sifra = Ocisti(txtSifra.Text);
        string naziv = Ocisti(txtNaziv.Text);
        string vrsta = Ocisti(ddlVrsta.SelectedValue);
        string pekar = Ocisti(txtPekar.Text);

        // 1. provera unosa
        if (sifra == "" || naziv == "" || pekar == "")
        {
            Poruka("Popunite šifru, naziv i pekara.");
            return;
        }
        if (!fuSlika.HasFile)
        {
            Poruka("Izaberite sliku artikla.");
            return;
        }

        string ekstenzija = Path.GetExtension(fuSlika.FileName).ToLower();
        if (ekstenzija != ".jpg" && ekstenzija != ".jpeg" && ekstenzija != ".png" && ekstenzija != ".gif")
        {
            Poruka("Dozvoljeni formati slike su jpg, jpeg, png i gif.");
            return;
        }

        try
        {
            string fajl = Server.MapPath("~/App_Data/pekara.txt");

            // 2. sifra mora biti jedinstvena
            if (SifraPostoji(fajl, sifra))
            {
                Poruka("Artikal sa šifrom " + sifra + " već postoji.");
                return;
            }

            // 3. cuvanje slike u folderu Slike (ako ime vec postoji, dodaje se vreme)
            string imeSlike = Path.GetFileName(fuSlika.FileName);
            if (File.Exists(Server.MapPath("~/Slike/" + imeSlike)))
                imeSlike = DateTime.Now.Ticks + "_" + imeSlike;
            fuSlika.SaveAs(Server.MapPath("~/Slike/" + imeSlike));

            // 4. upis u pekara.txt (StreamWriter, true = dopisivanje na kraj fajla)
            using (StreamWriter pisac = new StreamWriter(fajl, true))
            {
                pisac.WriteLine(sifra + "|" + naziv + "|" + vrsta + "|" + pekar + "|Slike/" + imeSlike);
            }

            Poruka("Artikal \"" + Server.HtmlEncode(naziv) + "\" je uspešno dodat.");
            txtSifra.Text = "";
            txtNaziv.Text = "";
            txtPekar.Text = "";
            ddlVrsta.SelectedIndex = 0;
        }
        catch (Exception ex)
        {
            Poruka("Greška pri upisu: " + Server.HtmlEncode(ex.Message));
        }
    }

    // Prolazi kroz pekara.txt (StreamReader) i trazi istu sifru
    private bool SifraPostoji(string fajl, string sifra)
    {
        if (!File.Exists(fajl))
            return false;

        using (StreamReader citac = new StreamReader(fajl))
        {
            string linija;
            while ((linija = citac.ReadLine()) != null)
            {
                string[] d = linija.Split('|');
                if (d.Length == 5 && d[0].Trim().ToLower() == sifra.ToLower())
                    return true;
            }
        }
        return false;
    }

    // '|' i novi red bi pokvarili format fajla pa se zamenjuju
    private string Ocisti(string tekst)
    {
        return tekst.Replace('|', '/').Replace('\r', ' ').Replace('\n', ' ').Trim();
    }

    private void Poruka(string tekst)
    {
        lblPoruka.Text = tekst;
    }
</script>
<!DOCTYPE html>
<html>
<head runat="server">
    <meta charset="utf-8" />
    <title>Pekara - Dodavanje artikla</title>
</head>
<body>
    <form id="form1" runat="server">
        <h1>Pekara</h1>
        <div>
            <a href="Prikaz.aspx">Prikaz</a>
            <a href="Pretraga.aspx">Pretraga</a>
            <a href="Dodavanje.aspx">Dodavanje artikla</a>
        </div>
        <h2>Dodavanje novog artikla</h2>
        <p>Šifra proizvoda:<br /><asp:TextBox ID="txtSifra" runat="server" MaxLength="20" /></p>
        <p>Naziv artikla:<br /><asp:TextBox ID="txtNaziv" runat="server" MaxLength="50" /></p>
        <p>Vrsta artikla:<br />
            <asp:DropDownList ID="ddlVrsta" runat="server">
                <asp:ListItem>Hleb</asp:ListItem>
                <asp:ListItem>Pecivo</asp:ListItem>
                <asp:ListItem>Pita</asp:ListItem>
                <asp:ListItem>Torta</asp:ListItem>
                <asp:ListItem>Kolač</asp:ListItem>
            </asp:DropDownList></p>
        <p>Pekar:<br /><asp:TextBox ID="txtPekar" runat="server" MaxLength="50" /></p>
        <p>Slika:<br /><asp:FileUpload ID="fuSlika" runat="server" /></p>
        <asp:Button ID="btnDodaj" runat="server" Text="Dodaj artikal" OnClick="btnDodaj_Click" />
        <p><asp:Label ID="lblPoruka" runat="server" /></p>
    </form>
</body>
</html>
