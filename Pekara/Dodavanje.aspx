<%@ Page Language="C#" AutoEventWireup="true" CodeBehind="Dodavanje.aspx.cs" Inherits="Dodavanje" %>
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
