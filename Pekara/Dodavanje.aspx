<%@ Page Title="Dodavanje artikla" Language="C#" MasterPageFile="~/Site.master" AutoEventWireup="true" CodeBehind="Dodavanje.aspx.cs" Inherits="Dodavanje" %>

<asp:Content ID="Content1" ContentPlaceHolderID="MainContent" runat="server">
    <h2>Dodavanje novog artikla</h2>

    <div class="form-box">
        <div class="row">
            <label for="<%= txtSifra.ClientID %>">Šifra proizvoda</label>
            <asp:TextBox ID="txtSifra" runat="server" MaxLength="20" />
            <asp:RequiredFieldValidator runat="server" ControlToValidate="txtSifra" Display="Dynamic"
                CssClass="error" ErrorMessage="Šifra je obavezna." />
            <asp:RegularExpressionValidator runat="server" ControlToValidate="txtSifra" Display="Dynamic"
                CssClass="error" ValidationExpression="^[A-Za-z0-9\-]+$"
                ErrorMessage="Dozvoljena su slova, cifre i crtica." />
        </div>

        <div class="row">
            <label for="<%= txtNaziv.ClientID %>">Naziv artikla</label>
            <asp:TextBox ID="txtNaziv" runat="server" MaxLength="60" />
            <asp:RequiredFieldValidator runat="server" ControlToValidate="txtNaziv" Display="Dynamic"
                CssClass="error" ErrorMessage="Naziv je obavezan." />
        </div>

        <div class="row">
            <label for="<%= ddlVrsta.ClientID %>">Vrsta artikla</label>
            <asp:DropDownList ID="ddlVrsta" runat="server">
                <asp:ListItem Text="Hleb" />
                <asp:ListItem Text="Pecivo" />
                <asp:ListItem Text="Pita" />
                <asp:ListItem Text="Torta" />
                <asp:ListItem Text="Kolač" />
                <asp:ListItem Text="Ostalo" />
            </asp:DropDownList>
        </div>

        <div class="row">
            <label for="<%= txtPekar.ClientID %>">Pekar</label>
            <asp:TextBox ID="txtPekar" runat="server" MaxLength="60" />
            <asp:RequiredFieldValidator runat="server" ControlToValidate="txtPekar" Display="Dynamic"
                CssClass="error" ErrorMessage="Ime pekara je obavezno." />
        </div>

        <div class="row">
            <label for="<%= fuSlika.ClientID %>">Slika (jpg, png, gif)</label>
            <asp:FileUpload ID="fuSlika" runat="server" accept=".jpg,.jpeg,.png,.gif" />
            <asp:RequiredFieldValidator runat="server" ControlToValidate="fuSlika" Display="Dynamic"
                CssClass="error" ErrorMessage="Izaberite sliku." />
        </div>

        <asp:Button ID="btnDodaj" runat="server" Text="Dodaj artikal" CssClass="btn" OnClick="btnDodaj_Click" />
        <asp:Label ID="lblPoruka" runat="server" />
    </div>
</asp:Content>
