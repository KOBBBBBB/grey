<%@ Page Language="C#" AutoEventWireup="true" CodeBehind="Prikaz.aspx.cs" Inherits="Prikaz" %>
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
