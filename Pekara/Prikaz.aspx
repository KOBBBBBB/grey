<%@ Page Language="C#" AutoEventWireup="true" CodeFile="Prikaz.aspx.cs" Inherits="Prikaz" %>
<!DOCTYPE html>
<html>
<head runat="server">
    <meta charset="utf-8" />
    <title>Pekara - Prikaz</title>
</head>
<body>
    <form id="form1" runat="server">
        <h1>Pekara</h1>
        <div>
            <a href="Prikaz.aspx">Prikaz</a>
            <a href="Pretraga.aspx">Pretraga</a>
            <a href="Dodavanje.aspx">Dodavanje artikla</a>
        </div>
        <h2>Prikaz artikala</h2>
        <asp:GridView ID="gvArtikli" runat="server" AutoGenerateColumns="false" GridLines="Both" CellPadding="5"
            EmptyDataText="Nema artikala u pekara.txt.">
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
