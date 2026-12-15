<%@ Page Title="Pretraga" Language="C#" MasterPageFile="~/Site.Master" AutoEventWireup="true" CodeBehind="Pretraga.aspx.cs" Inherits="pekara.Pretraga" %>

<asp:Content ID="Content1" ContentPlaceHolderID="MainContent" runat="server">
    <h2>Pretraga artikala</h2>
    <table class="unos">
        <tr>
            <td>Šifra proizvoda:</td>
            <td><asp:TextBox ID="txtSifra" runat="server"></asp:TextBox></td>
        </tr>
        <tr>
            <td>Naziv artikla:</td>
            <td><asp:TextBox ID="txtNaziv" runat="server"></asp:TextBox></td>
        </tr>
        <tr>
            <td>Vrsta artikla:</td>
            <td><asp:TextBox ID="txtVrsta" runat="server"></asp:TextBox></td>
        </tr>
        <tr>
            <td>Pekar:</td>
            <td><asp:TextBox ID="txtPekar" runat="server"></asp:TextBox></td>
        </tr>
        <tr>
            <td></td>
            <td><asp:Button ID="Button1" runat="server" Text="Traži" OnClick="Button1_Click" /></td>
        </tr>
        <tr>
            <td colspan="2"><asp:Label ID="lblPoruka" runat="server" Text=""></asp:Label></td>
        </tr>
    </table>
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
