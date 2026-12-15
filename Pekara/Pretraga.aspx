<%@ Page Language="C#" AutoEventWireup="true" CodeFile="Pretraga.aspx.cs" Inherits="Pretraga" %>
<!DOCTYPE html>
<html>
<head runat="server">
    <meta charset="utf-8" />
    <title>Pekara - Pretraga</title>
</head>
<body>
    <form id="form1" runat="server">
        <h1>Pekara</h1>
        <div>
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
        <asp:GridView ID="gvRezultati" runat="server" AutoGenerateColumns="false" GridLines="Both" CellPadding="5"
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
