<%@ Page Language="C#" %>
<%@ Import Namespace="System.IO" %>
<%@ Import Namespace="System.Data" %>
<script runat="server">
    protected void btnDodaj_Click(object sender, EventArgs e)
    {
        if (txtSifra.Text == "" || txtNaziv.Text == "" || txtVrsta.Text == "" || txtPekar.Text == "" || !fuSlika.HasFile)
        {
            lblPoruka.Text = "Popunite sva polja i izaberite sliku.";
            return;
        }

        // slika se cuva u folderu Slike unutar projekta
        string imeSlike = Path.GetFileName(fuSlika.FileName);
        fuSlika.SaveAs(Server.MapPath("~/Slike/" + imeSlike));

        // novi red se dopisuje na kraj pekara.txt (true = append)
        StreamWriter sw = new StreamWriter(Server.MapPath("~/App_Data/pekara.txt"), true);
        sw.WriteLine(txtSifra.Text + "|" + txtNaziv.Text + "|" + txtVrsta.Text + "|" + txtPekar.Text + "|Slike/" + imeSlike);
        sw.Close();

        lblPoruka.Text = "Artikal je dodat.";
        txtSifra.Text = "";
        txtNaziv.Text = "";
        txtVrsta.Text = "";
        txtPekar.Text = "";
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
        <a href="Prikaz.aspx">Prikaz</a> | <a href="Pretraga.aspx">Pretraga</a> | <a href="Dodavanje.aspx">Dodavanje artikla</a>
        <h2>Dodavanje novog artikla</h2>
        Šifra proizvoda: <br /><asp:TextBox ID="txtSifra" runat="server" /><br />
        Naziv artikla: <br /><asp:TextBox ID="txtNaziv" runat="server" /><br />
        Vrsta artikla: <br /><asp:TextBox ID="txtVrsta" runat="server" /><br />
        Pekar: <br /><asp:TextBox ID="txtPekar" runat="server" /><br />
        Slika: <br /><asp:FileUpload ID="fuSlika" runat="server" /><br /><br />
        <asp:Button ID="btnDodaj" runat="server" Text="Dodaj" OnClick="btnDodaj_Click" />
        <br />
        <asp:Label ID="lblPoruka" runat="server" />
    </form>
</body>
</html>
