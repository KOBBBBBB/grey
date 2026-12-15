<%@ Page Title="Prikaz" Language="C#" MasterPageFile="~/Site.Master" AutoEventWireup="true" CodeBehind="Default.aspx.cs" Inherits="pekara._Default" %>

<asp:Content ID="Content1" ContentPlaceHolderID="MainContent" runat="server">
    <h2>Prikaz artikala</h2>
    <asp:GridView ID="GridView1" runat="server" AutoGenerateColumns="False" CssClass="grid">
        <Columns>
            <asp:BoundField HeaderText="Šifra proizvoda" DataField="Sifra" />
            <asp:BoundField HeaderText="Naziv artikla" DataField="Naziv" />
            <asp:BoundField HeaderText="Vrsta artikla" DataField="Vrsta" />
            <asp:BoundField HeaderText="Pekar" DataField="Pekar" />
            <asp:ImageField HeaderText="Slika" DataImageUrlField="PutanjaSlike" />
        </Columns>
    </asp:GridView>
</asp:Content>
