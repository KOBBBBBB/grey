<%@ Page Title="Pretraga" Language="C#" MasterPageFile="~/Site.master" AutoEventWireup="true" CodeBehind="Pretraga.aspx.cs" Inherits="Pretraga" %>

<asp:Content ID="Content1" ContentPlaceHolderID="MainContent" runat="server">
    <h2>Pretraga artikala</h2>

    <asp:Panel runat="server" CssClass="search-bar" DefaultButton="btnTrazi">
        <asp:TextBox ID="txtUpit" runat="server" placeholder="Unesite pojam..." />
        <asp:DropDownList ID="ddlPolje" runat="server">
            <asp:ListItem Value="svi" Text="Sva polja" Selected="True" />
            <asp:ListItem Value="sifra" Text="Šifra proizvoda" />
            <asp:ListItem Value="naziv" Text="Naziv artikla" />
            <asp:ListItem Value="vrsta" Text="Vrsta artikla" />
            <asp:ListItem Value="pekar" Text="Pekar" />
        </asp:DropDownList>
        <asp:Button ID="btnTrazi" runat="server" Text="Pretraži" CssClass="btn" OnClick="btnTrazi_Click" />
    </asp:Panel>

    <asp:Label ID="lblRezultat" runat="server" />

    <asp:GridView ID="gvRezultati" runat="server" AutoGenerateColumns="false" CssClass="grid"
        AllowPaging="true" PageSize="8" OnPageIndexChanging="gvRezultati_PageIndexChanging"
        PagerStyle-CssClass="pager" GridLines="None"
        EmptyDataText="Nijedan artikal ne odgovara pretrazi.">
        <Columns>
            <asp:BoundField DataField="Sifra" HeaderText="Šifra proizvoda" />
            <asp:BoundField DataField="Naziv" HeaderText="Naziv artikla" />
            <asp:BoundField DataField="Vrsta" HeaderText="Vrsta artikla" />
            <asp:BoundField DataField="Pekar" HeaderText="Pekar" />
            <asp:TemplateField HeaderText="Slika">
                <ItemTemplate>
                    <asp:Image runat="server" ImageUrl='<%# "~/" + Eval("PutanjaSlike") %>'
                        AlternateText='<%# Eval("Naziv") %>' />
                </ItemTemplate>
            </asp:TemplateField>
        </Columns>
    </asp:GridView>
</asp:Content>
