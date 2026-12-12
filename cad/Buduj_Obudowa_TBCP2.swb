Option Explicit

' ==========================================================================================
' MAKRO SOLIDWORKS: Obudowa IP67 + montaz pod sonde Tekbox TBCP2 (fi 73 / fi 32 x 20 mm)
' Projekt: Railway EMC Fingerprint (Mehaton AGH / EC Engineering)
'
' JAK URUCHOMIC (15 sekund):
'   1. SolidWorks: Narzedzia -> Makro -> Uruchom...
'   2. Wskaz plik: cad\Buduj_Obudowa_TBCP2.swb
'      (jesli filtr pokazuje tylko *.swp, przelacz typ pliku na *.swb)
'   Makro samo otwiera NOWA czesc i buduje zlozenie.
'
' CO POWSTAJE (osobne bryly, juz pokolorowane):
'   - Tekbox TBCP2 (niebieski pierscien + srebrna klamra po lewej + zlacze N u gory)
'   - Kolyska dolna Al (kieszen fi 74 na sonde + kieszen blokujaca klamre + scianki czolowe)
'   - Pokrywa gorna Al (UKRYTA - PPM na bryle -> Pokaz, zeby zamknac kasete IP67)
'   - Tuleja PEEK fi 32 z kolnierzami (brak zwartego zwoju)
'   - Stolik Omega 316L (spod na Y=0, 2x otwor fi 9 w rozstawie 80 mm)
'   - Kabel CH1 fi 18 (os na Y=86)
'
' WIAZANIE Z PODWOZIE_EZT_TC1:
'   Wspolplaszczyznowe: spod stopek Omega (Y=0) <-> gora polki podwozia (Y=130)
'   2x Wspolosiowe: otwory fi 9 (X=32, Z=26 i Z=106) <-> otwory fi 9 polki (Z=240 i Z=320)
'   Po zwiazaniu os kabla obudowy wpada dokladnie w os kabla podwozia (Y=216, Z=280).
'   Zostaw w zlozeniu TYLKO jeden czarny kabel (ukryj drugi).
' ==========================================================================================

Dim swApp As Object
Dim swModel As Object
Dim swSkMgr As Object
Dim swFeatMgr As Object

Dim planeFront As Object
Dim planeTop As Object
Dim planeRight As Object

Dim errLog As String

Const swEndCondBlind As Long = 0
Const swStartSketchPlane As Long = 0
Const swRefPlaneDist As Long = 8

' Srodek sondy w tej czesci: X=32 (wzdloz kabla), Y=86 (nad spodem stopki), Z=66
Const CX As Double = 32
Const CY As Double = 86
Const CZ As Double = 66

Sub main()
    Set swApp = Application.SldWorks

    Dim defTpl As String
    defTpl = swApp.GetUserPreferenceStringValue(8)
    If Len(defTpl) > 0 Then
        Set swModel = swApp.NewDocument(defTpl, 0, 0, 0)
    End If
    If swModel Is Nothing Then
        Set swModel = swApp.ActiveDoc
    End If
    If swModel Is Nothing Then
        MsgBox "Nie moge otworzyc nowej czesci. Ustaw szablon czesci (Opcje -> Szablony domyslne) i uruchom makro ponownie.", vbExclamation
        Exit Sub
    End If
    If swModel.GetType <> 1 Then
        MsgBox "Aktywny dokument nie jest czescia. Otworz nowa czesc i uruchom makro ponownie.", vbExclamation
        Exit Sub
    End If

    Set swSkMgr = swModel.SketchManager
    Set swFeatMgr = swModel.FeatureManager

    If Not FindBasePlanes() Then
        MsgBox "Nie znaleziono 3 bazowych plaszczyzn.", vbCritical
        Exit Sub
    End If

    errLog = ""
    swModel.ClearSelection2 True
    swSkMgr.DisplayWhenAdded = False

    Dim f As Object
    Dim fCover As Object
    Dim fCoverL As Object
    Dim fCoverR As Object

    ' ----- 1. STOLIK OMEGA 316L (Y = 0..40). Otwory fi 9 juz w plycie. -----
    Set f = MakeBox(0, 4, CZ - 36, 64, 40, CZ - 32, False)
    CheckFeat f, "Sciana lewa Omega"
    Set f = MakeBox(0, 4, CZ + 32, 64, 40, CZ + 36, True)
    CheckFeat f, "Sciana prawa Omega"
    Set f = MakePlateWithHolesY(0, CZ - 32, 64, CZ + 32, 36, 4, CX, CZ - 20, CX, CZ + 20, 3.3, True)
    CheckFeat f, "Polka Omega"
    Set f = MakePlateWithHolesY(0, CZ - 55, 64, CZ - 32, 0, 4, CX, CZ - 40, CX, CZ - 40, 4.5, True)
    CheckFeat f, "Stopa lewa Omega"
    Set f = MakePlateWithHolesY(0, CZ + 32, 64, CZ + 55, 0, 4, CX, CZ + 40, CX, CZ + 40, 4.5, True)
    CheckFeat f, "Stopa prawa Omega"
    ColorBody f, 120, 128, 138
    NameFeat f, "Omega_316L"

    ' ----- 2. KOLYSKA DOLNA (kieszen fi 74 + blokada klamry + zamkniete scianki czolowe) -----
    Set f = ExtrudeProfile(21.5, 21, False, 1)
    CheckFeat f, "Kolyska srodek"
    ColorBody f, 186, 194, 204
    NameFeat f, "Kolyska_srodek"
    Set f = ExtrudeProfile(13, 8.5, False, 2)
    CheckFeat f, "Scianka czolowa L"
    ColorBody f, 186, 194, 204
    NameFeat f, "Scianka_L"
    Set f = ExtrudeProfile(42.5, 8.5, False, 2)
    CheckFeat f, "Scianka czolowa P"
    ColorBody f, 186, 194, 204
    NameFeat f, "Scianka_P"

    ' ----- 3. POKRYWA GORNA (osobne bryly, na koncu ukryte, zeby widac bylo sonde) -----
    Set fCover = ExtrudeProfile(21.5, 21, False, 3)
    CheckFeat fCover, "Pokrywa srodek"
    ColorBody fCover, 168, 176, 186
    NameFeat fCover, "Pokrywa_srodek"
    Set fCoverL = ExtrudeProfile(13, 8.5, False, 4)
    CheckFeat fCoverL, "Pokrywa L"
    ColorBody fCoverL, 168, 176, 186
    NameFeat fCoverL, "Pokrywa_L"
    Set fCoverR = ExtrudeProfile(42.5, 8.5, False, 4)
    CheckFeat fCoverR, "Pokrywa P"
    ColorBody fCoverR, 168, 176, 186
    NameFeat fCoverR, "Pokrywa_P"

    ' ----- 4. TEKBOX TBCP2 (niebieski pierscien, okno fi 32, grubosc 20 mm) -----
    Set f = MakeTubeX(CY, CZ, 36.5, 16.4, CX - 10, 20, False)
    CheckFeat f, "Tekbox TBCP2"
    ColorBody f, 37, 99, 235
    NameFeat f, "Tekbox_TBCP2"

    ' Klamra po lewej (jak na zdjeciu, 9:00) - miesci sie w kieszeni kolyski, nie da sie jej otworzyc
    Set f = MakeBox(CX - 7, CY - 13, CZ - 44.5, CX + 7, CY + 13, CZ - 36, False)
    CheckFeat f, "Klamra"
    ColorBody f, 214, 218, 224
    NameFeat f, "Klamra"

    ' Zlacze N-female u gory (12:00). Czesc chowa sie w kominku pokrywy, koncowka wystaje.
    Set f = MakeCylY(CX, CZ, 8, CY + 34, 28, False)
    CheckFeat f, "Zlacze N"
    ColorBody f, 214, 218, 224
    NameFeat f, "Zlacze_N"

    ' ----- 5. TULEJA PEEK (fi 32 x 46, kolnierze fi 44) - izoluje aluminium od ekranu kabla -----
    Set f = MakeTubeX(CY, CZ, 16, 9.2, CX - 23, 46, False)
    CheckFeat f, "Tuleja PEEK"
    ColorBody f, 56, 189, 248
    NameFeat f, "Tuleja_PEEK"
    Set f = MakeTubeX(CY, CZ, 22, 16.15, CX - 23, 4, False)
    CheckFeat f, "Kolnierz A"
    ColorBody f, 56, 189, 248
    NameFeat f, "Kolnierz_A"
    Set f = MakeTubeX(CY, CZ, 22, 16.15, CX + 19, 4, False)
    CheckFeat f, "Kolnierz B"
    ColorBody f, 56, 189, 248
    NameFeat f, "Kolnierz_B"

    ' ----- 6. KABEL CH1 fi 18 -----
    Set f = MakeCylX(CY, CZ, 8.8, 0, 100, False)
    CheckFeat f, "Kabel CH1"
    ColorBody f, 25, 28, 32
    NameFeat f, "Kabel_CH1"

    ' Pokrywe zostawiamy w drzewie, ale ukryta. Render od razu pokazuje sonde w kolysce
    TryHide fCover
    TryHide fCoverL
    TryHide fCoverR

    On Error Resume Next
    swModel.SetUserPreferenceToggle 9, False
    On Error GoTo 0

    swSkMgr.DisplayWhenAdded = True
    swModel.ClearSelection2 True
    swModel.EditRebuild3
    swModel.ShowNamedView2 "*Isometric", 7
    swModel.ViewZoomtofit2

    If Len(errLog) > 0 Then
        MsgBox "Model powstaly, ale te kroki zwrocily pusty wynik:" & vbCrLf & errLog, vbExclamation, "Obudowa TBCP2"
    Else
        MsgBox "Gotowe: obudowa IP67 pod Tekbox TBCP2." & vbCrLf & vbCrLf & _
               "Pokrywa gorna jest UKRYTA (niebieski Tekbox widac w kolysce)." & vbCrLf & _
               "Zeby zamknac kasete: folder Bryly -> PPM Pokrywa_* -> Pokaz." & vbCrLf & _
               "Na renderze mozesz zostawic pokrywe polprzezroczysta." & vbCrLf & vbCrLf & _
               "Zapisz jako Obudowa_TBCP2.SLDPRT." & vbCrLf & _
               "W zlozeniu z podwoziem:" & vbCrLf & _
               "1) Spod stopek Omega (Y=0) wspolplaszczyznowo z polka (Y=130)" & vbCrLf & _
               "2) 2x wspolosiowo otwory fi 9 (rozstaw 80 mm)" & vbCrLf & _
               "3) Zostaw tylko jeden czarny kabel.", vbInformation, "Railway EMC Fingerprint"
    End If
End Sub

Private Sub CheckFeat(feat As Object, stepLabel As String)
    If feat Is Nothing Then
        errLog = errLog & " - " & stepLabel & vbCrLf
    End If
End Sub

Private Sub NameFeat(feat As Object, newName As String)
    On Error Resume Next
    If Not feat Is Nothing Then feat.Name = newName
    On Error GoTo 0
End Sub

Private Sub TryHide(feat As Object)
    On Error Resume Next
    If feat Is Nothing Then Exit Sub
    Dim vFaces As Variant
    vFaces = feat.GetFaces
    If IsEmpty(vFaces) Then Exit Sub
    Dim fc As Object
    Set fc = vFaces(0)
    If fc Is Nothing Then Exit Sub
    Dim bd As Object
    Set bd = fc.GetBody
    If bd Is Nothing Then Exit Sub
    swModel.ClearSelection2 True
    bd.Select2 False, Nothing
    swModel.HideSolidBody
    On Error GoTo 0
End Sub

Private Function FindBasePlanes() As Boolean
    Dim feat As Object
    Dim countPlanes As Integer
    countPlanes = 0
    Set feat = swModel.FirstFeature
    Do While Not feat Is Nothing
        If feat.GetTypeName2 = "RefPlane" Then
            countPlanes = countPlanes + 1
            If countPlanes = 1 Then Set planeFront = feat
            If countPlanes = 2 Then Set planeTop = feat
            If countPlanes = 3 Then
                Set planeRight = feat
                Exit Do
            End If
        End If
        Set feat = feat.GetNextFeature
    Loop
    FindBasePlanes = (countPlanes >= 3)
End Function

Private Function GetOffsetPlane(basePlane As Object, offsetMm As Double) As Object
    If Abs(offsetMm) < 0.001 Then
        Set GetOffsetPlane = basePlane
        Exit Function
    End If
    swModel.ClearSelection2 True
    basePlane.Select2 False, 0
    Dim p As Object
    Set p = swFeatMgr.InsertRefPlane(swRefPlaneDist, offsetMm / 1000#, 0, 0, 0, 0)
    On Error Resume Next
    p.Visible = 0
    On Error GoTo 0
    Set GetOffsetPlane = p
End Function

Private Sub SelectLastSketch()
    If swModel.SelectionManager.GetSelectedObjectCount2(-1) > 0 Then
        Exit Sub
    End If
    Dim lastFeat As Object
    Set lastFeat = swModel.FeatureByPositionReverse(0)
    If Not lastFeat Is Nothing Then
        lastFeat.Select2 False, 0
    End If
End Sub

' mode: 1 kolyska (duza kieszen), 2 scianka dolna (otwor fi 35),
'       3 pokrywa (duza kieszen + kominek), 4 scianka gorna (otwor fi 35)
Private Function ExtrudeProfile(xStart As Double, depthMm As Double, mergeBodies As Boolean, mode As Integer) As Object
    Dim pl As Object
    Set pl = GetOffsetPlane(planeRight, xStart)

    swModel.ClearSelection2 True
    pl.Select2 False, 0
    swSkMgr.InsertSketch True
    swSkMgr.AddToDB = True
    DrawHousingProfile mode
    swSkMgr.AddToDB = False
    swSkMgr.InsertSketch True
    SelectLastSketch

    Set ExtrudeProfile = swFeatMgr.FeatureExtrusion3(True, False, False, _
        swEndCondBlind, swEndCondBlind, depthMm / 1000#, 0#, _
        False, False, False, False, 0#, 0#, _
        False, False, False, False, _
        mergeBodies, True, True, _
        swStartSketchPlane, 0#, False)
End Function

' Szkic na plaszczyznie Right: sx = -Z, sy = +Y. Jeden zamkniety kontur materialu.
Private Sub DrawHousingProfile(mode As Integer)
    Dim zNotch As Double
    zNotch = CZ - Sqr(37# * 37# - 15# * 15#)

    If mode = 1 Then
        Ln CZ - 37, 40, CZ + 37, 40
        Ln CZ + 37, 40, CZ + 55, 58
        Ln CZ + 55, 58, CZ + 55, 74
        Ln CZ + 55, 74, CZ + 66, 74
        Ln CZ + 66, 74, CZ + 66, CY
        Ln CZ + 66, CY, CZ + 37, CY
        Arc CZ + 37, CY, zNotch, CY - 15, CZ, CY - 37
        Ln zNotch, CY - 15, CZ - 46.5, CY - 15
        Ln CZ - 46.5, CY - 15, CZ - 46.5, CY
        Ln CZ - 46.5, CY, CZ - 66, CY
        Ln CZ - 66, CY, CZ - 66, 74
        Ln CZ - 66, 74, CZ - 55, 74
        Ln CZ - 55, 74, CZ - 55, 58
        Ln CZ - 55, 58, CZ - 37, 40
    ElseIf mode = 2 Then
        Ln CZ - 37, 40, CZ + 37, 40
        Ln CZ + 37, 40, CZ + 55, 58
        Ln CZ + 55, 58, CZ + 55, 74
        Ln CZ + 55, 74, CZ + 66, 74
        Ln CZ + 66, 74, CZ + 66, CY
        Ln CZ + 66, CY, CZ + 17.5, CY
        Arc CZ + 17.5, CY, CZ - 17.5, CY, CZ, CY - 17.5
        Ln CZ - 17.5, CY, CZ - 66, CY
        Ln CZ - 66, CY, CZ - 66, 74
        Ln CZ - 66, 74, CZ - 55, 74
        Ln CZ - 55, 74, CZ - 55, 58
        Ln CZ - 55, 58, CZ - 37, 40
    ElseIf mode = 3 Then
        Ln CZ - 66, CY, CZ - 66, 98
        Ln CZ - 66, 98, CZ - 55, 98
        Ln CZ - 55, 98, CZ - 55, 116
        Ln CZ - 55, 116, CZ - 37, 134
        Ln CZ - 37, 134, CZ - 18, 134
        Ln CZ - 18, 134, CZ - 18, 144
        Ln CZ - 18, 144, CZ + 18, 144
        Ln CZ + 18, 144, CZ + 18, 134
        Ln CZ + 18, 134, CZ + 37, 134
        Ln CZ + 37, 134, CZ + 55, 116
        Ln CZ + 55, 116, CZ + 55, 98
        Ln CZ + 55, 98, CZ + 66, 98
        Ln CZ + 66, 98, CZ + 66, CY
        Ln CZ + 66, CY, CZ + 37, CY
        Arc CZ + 37, CY, zNotch, CY + 15, CZ, CY + 37
        Ln zNotch, CY + 15, CZ - 46.5, CY + 15
        Ln CZ - 46.5, CY + 15, CZ - 46.5, CY
        Ln CZ - 46.5, CY, CZ - 66, CY
    Else
        Ln CZ - 66, CY, CZ - 66, 98
        Ln CZ - 66, 98, CZ - 55, 98
        Ln CZ - 55, 98, CZ - 55, 116
        Ln CZ - 55, 116, CZ - 37, 134
        Ln CZ - 37, 134, CZ + 37, 134
        Ln CZ + 37, 134, CZ + 55, 116
        Ln CZ + 55, 116, CZ + 55, 98
        Ln CZ + 55, 98, CZ + 66, 98
        Ln CZ + 66, 98, CZ + 66, CY
        Ln CZ + 66, CY, CZ + 17.5, CY
        Arc CZ + 17.5, CY, CZ - 17.5, CY, CZ, CY + 17.5
        Ln CZ - 17.5, CY, CZ - 66, CY
    End If
End Sub

' Linia w ukladzie swiata (Z, Y) -> szkic Right (sx=-Z, sy=Y)
Private Sub Ln(z1 As Double, y1 As Double, z2 As Double, y2 As Double)
    swSkMgr.CreateLine -z1 / 1000#, y1 / 1000#, 0#, -z2 / 1000#, y2 / 1000#, 0#
End Sub

' Luk 3-punktowy: poczatek, koniec, punkt na luku (uklad swiata Z, Y)
Private Sub Arc(z1 As Double, y1 As Double, z2 As Double, y2 As Double, z3 As Double, y3 As Double)
    swSkMgr.Create3PointArc -z1 / 1000#, y1 / 1000#, 0#, _
                            -z2 / 1000#, y2 / 1000#, 0#, _
                            -z3 / 1000#, y3 / 1000#, 0#
End Sub

Private Function MakeBox(x1 As Double, y1 As Double, z1 As Double, _
                         x2 As Double, y2 As Double, z2 As Double, _
                         mergeBodies As Boolean) As Object
    Dim pl As Object
    Set pl = GetOffsetPlane(planeFront, z1)

    swModel.ClearSelection2 True
    pl.Select2 False, 0
    swSkMgr.InsertSketch True
    swSkMgr.AddToDB = True
    swSkMgr.CreateCornerRectangle x1 / 1000#, y1 / 1000#, 0#, x2 / 1000#, y2 / 1000#, 0#
    swSkMgr.AddToDB = False
    swSkMgr.InsertSketch True
    SelectLastSketch

    Set MakeBox = swFeatMgr.FeatureExtrusion3(True, False, False, _
        swEndCondBlind, swEndCondBlind, (z2 - z1) / 1000#, 0#, _
        False, False, False, False, 0#, 0#, _
        False, False, False, False, _
        mergeBodies, True, True, _
        swStartSketchPlane, 0#, False)
End Function

' Plyta w plaszczyznie XZ, wyciagana w +Y. Dwa otwory (mozna podac ten sam punkt dwa razy).
Private Function MakePlateWithHolesY(x1 As Double, z1 As Double, x2 As Double, z2 As Double, _
                                     yStart As Double, thickY As Double, _
                                     hx1 As Double, hz1 As Double, _
                                     hx2 As Double, hz2 As Double, _
                                     holeRadiusMm As Double, mergeBodies As Boolean) As Object
    Dim pl As Object
    Set pl = GetOffsetPlane(planeTop, yStart)

    swModel.ClearSelection2 True
    pl.Select2 False, 0
    swSkMgr.InsertSketch True
    swSkMgr.AddToDB = True
    swSkMgr.CreateCornerRectangle x1 / 1000#, -z2 / 1000#, 0#, x2 / 1000#, -z1 / 1000#, 0#
    swSkMgr.CreateCircleByRadius hx1 / 1000#, -hz1 / 1000#, 0#, holeRadiusMm / 1000#
    If Abs(hx1 - hx2) > 0.01 Or Abs(hz1 - hz2) > 0.01 Then
        swSkMgr.CreateCircleByRadius hx2 / 1000#, -hz2 / 1000#, 0#, holeRadiusMm / 1000#
    End If
    swSkMgr.AddToDB = False
    swSkMgr.InsertSketch True
    SelectLastSketch

    Set MakePlateWithHolesY = swFeatMgr.FeatureExtrusion3(True, False, False, _
        swEndCondBlind, swEndCondBlind, thickY / 1000#, 0#, _
        False, False, False, False, 0#, 0#, _
        False, False, False, False, _
        mergeBodies, True, True, _
        swStartSketchPlane, 0#, False)
End Function

Private Function MakeCylX(cy As Double, cz As Double, rMm As Double, _
                          xStart As Double, lenMm As Double, mergeBodies As Boolean) As Object
    Dim pl As Object
    Set pl = GetOffsetPlane(planeRight, xStart)

    swModel.ClearSelection2 True
    pl.Select2 False, 0
    swSkMgr.InsertSketch True
    swSkMgr.AddToDB = True
    swSkMgr.CreateCircleByRadius -cz / 1000#, cy / 1000#, 0#, rMm / 1000#
    swSkMgr.AddToDB = False
    swSkMgr.InsertSketch True
    SelectLastSketch

    Set MakeCylX = swFeatMgr.FeatureExtrusion3(True, False, False, _
        swEndCondBlind, swEndCondBlind, lenMm / 1000#, 0#, _
        False, False, False, False, 0#, 0#, _
        False, False, False, False, _
        mergeBodies, True, True, _
        swStartSketchPlane, 0#, False)
End Function

Private Function MakeTubeX(cy As Double, cz As Double, rOut As Double, rIn As Double, _
                           xStart As Double, lenMm As Double, mergeBodies As Boolean) As Object
    Dim pl As Object
    Set pl = GetOffsetPlane(planeRight, xStart)

    swModel.ClearSelection2 True
    pl.Select2 False, 0
    swSkMgr.InsertSketch True
    swSkMgr.AddToDB = True
    swSkMgr.CreateCircleByRadius -cz / 1000#, cy / 1000#, 0#, rOut / 1000#
    swSkMgr.CreateCircleByRadius -cz / 1000#, cy / 1000#, 0#, rIn / 1000#
    swSkMgr.AddToDB = False
    swSkMgr.InsertSketch True
    SelectLastSketch

    Set MakeTubeX = swFeatMgr.FeatureExtrusion3(True, False, False, _
        swEndCondBlind, swEndCondBlind, lenMm / 1000#, 0#, _
        False, False, False, False, 0#, 0#, _
        False, False, False, False, _
        mergeBodies, True, True, _
        swStartSketchPlane, 0#, False)
End Function

' Walec wzdluz +Y. Na planeTop: sx = +X, sy = -Z.
Private Function MakeCylY(cx As Double, cz As Double, rMm As Double, _
                          yStart As Double, lenMm As Double, mergeBodies As Boolean) As Object
    Dim pl As Object
    Set pl = GetOffsetPlane(planeTop, yStart)

    swModel.ClearSelection2 True
    pl.Select2 False, 0
    swSkMgr.InsertSketch True
    swSkMgr.AddToDB = True
    swSkMgr.CreateCircleByRadius cx / 1000#, -cz / 1000#, 0#, rMm / 1000#
    swSkMgr.AddToDB = False
    swSkMgr.InsertSketch True
    SelectLastSketch

    Set MakeCylY = swFeatMgr.FeatureExtrusion3(True, False, False, _
        swEndCondBlind, swEndCondBlind, lenMm / 1000#, 0#, _
        False, False, False, False, 0#, 0#, _
        False, False, False, False, _
        mergeBodies, True, True, _
        swStartSketchPlane, 0#, False)
End Function

Private Sub ColorBody(feat As Object, r As Integer, g As Integer, b As Integer)
    On Error Resume Next
    If feat Is Nothing Then Exit Sub
    Dim mat(8) As Double
    mat(0) = r / 255#
    mat(1) = g / 255#
    mat(2) = b / 255#
    mat(3) = 0.55
    mat(4) = 0.7
    mat(5) = 0.4
    mat(6) = 0.25
    mat(7) = 0#
    mat(8) = 0#
    Dim vMat As Variant
    vMat = mat

    Dim vFaces As Variant
    vFaces = feat.GetFaces
    If Not IsEmpty(vFaces) Then
        Dim fFace As Object
        Set fFace = vFaces(0)
        If Not fFace Is Nothing Then
            Dim bBody As Object
            Set bBody = fFace.GetBody
            If Not bBody Is Nothing Then
                bBody.MaterialPropertyValues2 = vMat
            End If
        End If
    End If
    feat.SetMaterialPropertyValues2 vMat, 1, Empty
    On Error GoTo 0
End Sub
