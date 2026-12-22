<%@ Page Language="C#" AutoEventWireup="true" CodeBehind="Prikaz.aspx.cs" Inherits="Pekara.Prikaz" %>

<!DOCTYPE html>
<html>
<head runat="server">
    <meta charset="utf-8" />
    <title>Prikaz artikala</title>
</head>
<body>
    <form id="form1" runat="server">
        <a href="Prikaz.aspx">Prikaz</a> |
        <a href="Pretraga.aspx">Pretraga</a> |
        <a href="Dodavanje.aspx">Dodavanje</a>
        <h2>Prikaz artikala</h2>
        <asp:GridView ID="GridView1" runat="server" AutoGenerateColumns="false" EmptyDataText="Nema artikala.">
            <Columns>
                <asp:BoundField DataField="Sifra" HeaderText="Šifra" />
                <asp:BoundField DataField="Naziv" HeaderText="Naziv" />
                <asp:BoundField DataField="Vrsta" HeaderText="Vrsta" />
                <asp:BoundField DataField="Pekar" HeaderText="Pekar" />
                <asp:ImageField DataImageUrlField="Slika" HeaderText="Slika" ControlStyle-Width="100px" />
            </Columns>
        </asp:GridView>
    </form>
</body>
</html>
