<%@ Page Title="Prikaz" Language="C#" MasterPageFile="~/Site.master" AutoEventWireup="true" CodeBehind="Prikaz.aspx.cs" Inherits="Prikaz" %>

<asp:Content ID="Content1" ContentPlaceHolderID="MainContent" runat="server">
    <h2>Prikaz artikala</h2>

    <asp:GridView ID="gvArtikli" runat="server" AutoGenerateColumns="false" CssClass="grid"
        AllowPaging="true" PageSize="8" OnPageIndexChanging="gvArtikli_PageIndexChanging"
        PagerStyle-CssClass="pager" GridLines="None"
        EmptyDataText="Nema artikala u fajlu pekara.txt.">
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
