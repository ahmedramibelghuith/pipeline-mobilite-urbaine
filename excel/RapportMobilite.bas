Attribute VB_Name = "RapportMobilite"
Option Explicit

' Rapport hebdomadaire Citi Bike : lit les marts PostgreSQL et exporte un PDF.
' Prérequis : pilote psqlODBC 64 bits et une feuille "Parametres" avec
'   B1 = serveur, B2 = port, B3 = base, B4 = utilisateur,
'   B5 = date de début, B6 = date de fin.
' Le mot de passe est demandé à l'exécution, il n'est jamais enregistré.

Private Const FEUILLE_PARAM As String = "Parametres"

Public Sub GenererRapport()
    Dim cx As Object, du As String, au As String

    On Error GoTo Erreur
    With ThisWorkbook.Worksheets(FEUILLE_PARAM)
        du = Format$(CDate(.Range("B5").Value), "yyyy-mm-dd")
        au = Format$(CDate(.Range("B6").Value), "yyyy-mm-dd")
    End With

    Set cx = OuvrirConnexion()
    If cx Is Nothing Then Exit Sub
    Application.ScreenUpdating = False

    ChargerRequete cx, "Usage", _
        "SELECT jour, sum(trajets) AS trajets, " & _
        "sum(trajets) FILTER (WHERE type_velo = 'electrique') AS electriques, " & _
        "sum(minutes) / sum(trajets) AS duree_moyenne " & _
        "FROM mart.usage_horaire WHERE jour BETWEEN '" & du & "' AND '" & au & "' " & _
        "GROUP BY jour ORDER BY jour"

    ChargerRequete cx, "Rentabilite", _
        "SELECT s.nom, s.arrondissement, sum(j.departs) AS departs, " & _
        "sum(j.recette_usage + j.recette_abonnement) AS recette, " & _
        "sum(j.cout_usure + j.cout_exploitation) AS cout, " & _
        "sum(j.recette_usage + j.recette_abonnement - j.cout_usure - j.cout_exploitation) AS marge " & _
        "FROM mart.station_jour j JOIN dwh.dim_station s USING (station_id) " & _
        "WHERE j.jour BETWEEN '" & du & "' AND '" & au & "' " & _
        "GROUP BY s.station_id, s.nom, s.arrondissement ORDER BY marge DESC"

    MettreEnForme
    TracerCourbe
    ExporterPdf du, au

Fin:
    Application.ScreenUpdating = True
    If Not cx Is Nothing Then If cx.State = 1 Then cx.Close
    Exit Sub
Erreur:
    MsgBox "Rapport interrompu : " & Err.Description, vbExclamation
    Resume Fin
End Sub

Private Function OuvrirConnexion() As Object
    Dim cx As Object, mdp As String
    mdp = InputBox("Mot de passe PostgreSQL :", "Connexion")
    If Len(mdp) = 0 Then Exit Function

    Set cx = CreateObject("ADODB.Connection")
    With ThisWorkbook.Worksheets(FEUILLE_PARAM)
        cx.Open "Driver={PostgreSQL Unicode(x64)};Server=" & .Range("B1").Value & _
                ";Port=" & .Range("B2").Value & ";Database=" & .Range("B3").Value & _
                ";Uid=" & .Range("B4").Value & ";Pwd=" & mdp & ";"
    End With
    Set OuvrirConnexion = cx
End Function

Private Sub ChargerRequete(cx As Object, nomFeuille As String, sql As String)
    Dim ws As Worksheet, rs As Object, i As Long
    Set ws = Feuille(nomFeuille)
    ws.Cells.Clear

    Set rs = cx.Execute(sql)
    For i = 0 To rs.Fields.Count - 1
        ws.Cells(1, i + 1).Value = rs.Fields(i).Name
    Next i
    If rs.EOF Then Err.Raise vbObjectError + 1, , "aucune donnée pour " & nomFeuille
    ws.Range("A2").CopyFromRecordset rs
    rs.Close
End Sub

Private Function Feuille(nom As String) As Worksheet
    On Error Resume Next
    Set Feuille = ThisWorkbook.Worksheets(nom)
    On Error GoTo 0
    If Feuille Is Nothing Then
        Set Feuille = ThisWorkbook.Worksheets.Add( _
            After:=ThisWorkbook.Worksheets(ThisWorkbook.Worksheets.Count))
        Feuille.Name = nom
    End If
End Function

Private Sub MettreEnForme()
    Dim nom As Variant
    For Each nom In Array("Usage", "Rentabilite")
        With ThisWorkbook.Worksheets(nom)
            .Rows(1).Font.Bold = True
            .Columns("B:F").NumberFormat = "#,##0"
            .Columns("A:F").AutoFit
            .PageSetup.PrintTitleRows = "$1:$1"
        End With
    Next nom
    ThisWorkbook.Worksheets("Usage").Columns("A").NumberFormat = "dd/mm/yyyy"
    ThisWorkbook.Worksheets("Usage").Columns("D").NumberFormat = "0.0"

    ' marges négatives en rouge
    With ThisWorkbook.Worksheets("Rentabilite").Columns("F")
        .FormatConditions.Delete
        .FormatConditions.Add(Type:=xlCellValue, Operator:=xlLess, Formula1:="=0") _
            .Font.Color = RGB(192, 0, 0)
    End With
End Sub

Private Sub TracerCourbe()
    Dim ws As Worksheet, derniere As Long
    Set ws = ThisWorkbook.Worksheets("Usage")
    Do While ws.ChartObjects.Count > 0
        ws.ChartObjects(1).Delete
    Loop
    derniere = ws.Cells(ws.Rows.Count, 1).End(xlUp).Row

    With ws.ChartObjects.Add(ws.Range("F2").Left, ws.Range("F2").Top, 520, 280).Chart
        .ChartType = xlLine
        .SetSourceData ws.Range("A1:C" & derniere)
        .HasTitle = True
        .ChartTitle.Text = "Trajets par jour"
    End With
End Sub

Private Sub ExporterPdf(du As String, au As String)
    ThisWorkbook.Worksheets(Array("Usage", "Rentabilite")).Select
    ActiveSheet.ExportAsFixedFormat Type:=xlTypePDF, _
        Filename:=ThisWorkbook.Path & "\rapport_" & du & "_" & au & ".pdf"
    ThisWorkbook.Worksheets(FEUILLE_PARAM).Select
End Sub
