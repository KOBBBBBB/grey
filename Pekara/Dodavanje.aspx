<%@ Page Language="C#" AutoEventWireup="true" CodeFile="Dodavanje.aspx.cs" Inherits="Dodavanje" %>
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
