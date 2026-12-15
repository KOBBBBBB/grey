<%@ Page Title="Dodavanje artikla" Language="C#" MasterPageFile="~/Site.Master" AutoEventWireup="true" CodeBehind="Dodavanje.aspx.cs" Inherits="pekara.Dodavanje" %>

<asp:Content ID="Content1" ContentPlaceHolderID="MainContent" runat="server">
    <h2>Dodavanje novog artikla</h2>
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
            <td>Slika:</td>
            <td><asp:FileUpload ID="fuSlika" runat="server" /></td>
        </tr>
        <tr>
            <td></td>
            <td><asp:Button ID="Button1" runat="server" Text="Dodaj artikal" OnClick="Button1_Click" /></td>
        </tr>
        <tr>
            <td colspan="2"><asp:Label ID="lblPoruka" runat="server" Text=""></asp:Label></td>
        </tr>
    </table>
</asp:Content>
