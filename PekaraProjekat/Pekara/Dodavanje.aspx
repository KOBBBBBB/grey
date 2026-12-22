<%@ Page Language="C#" AutoEventWireup="true" CodeBehind="Dodavanje.aspx.cs" Inherits="Pekara.Dodavanje" %>

<!DOCTYPE html>
<html>
<head runat="server">
    <meta charset="utf-8" />
    <title>Dodavanje novog artikla</title>
</head>
<body>
    <form id="form1" runat="server">
        <a href="Prikaz.aspx">Prikaz</a> |
        <a href="Pretraga.aspx">Pretraga</a> |
        <a href="Dodavanje.aspx">Dodavanje</a>
        <h2>Dodavanje novog artikla</h2>
        Šifra: <asp:TextBox ID="txtSifra" runat="server" /><br /><br />
        Naziv: <asp:TextBox ID="txtNaziv" runat="server" /><br /><br />
        Vrsta: <asp:TextBox ID="txtVrsta" runat="server" /><br /><br />
        Pekar: <asp:TextBox ID="txtPekar" runat="server" /><br /><br />
        Slika: <asp:FileUpload ID="fuSlika" runat="server" /><br /><br />
        <asp:Button ID="btnDodaj" runat="server" Text="Dodaj" OnClick="btnDodaj_Click" />
        <asp:Label ID="lblPoruka" runat="server" />
    </form>
</body>
</html>
