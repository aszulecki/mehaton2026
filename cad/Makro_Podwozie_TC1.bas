Option Explicit

' ==========================================================================================
' MAKRO SOLIDWORKS: Wycinek podwozia EZT + podwieszona skrzynia przeksztaltnika TC1
' Projekt: Railway EMC Fingerprint (Mehaton AGH / EC Engineering)
'
' JAK URUCHOMIC W SOLIDWORKS (zajmuje 15 sekund):
'   1. W SolidWorks otworz nowa pusta Czesc: Plik -> Nowy -> Czesc (Part)
'   2. Kliknij w gornym menu: Narzedzia -> Makro -> Nowe... (Tools -> Macro -> New...)
'   3. Zapisz pod dowolna nazwa (np. Macro1.swp) - otworzy sie edytor VBA
'   4. Zaznacz caly domyslny tekst w oknie VBA (Ctrl+A), usun go i wklej CALY ten plik
'   5. Nacisnij klawisz F5 (zielony trojkat "Run") -> gotowy model 3D zbuduje sie w 2 sekundy!
'
' PUNKTY MONTAZOWE DOPASOWANE CO DO 0,01 mm DO TWOICH PODZESPOLOW:
'   - ASM-01 (Uchwyt Poka-Yoke CH3): dolny kolnierz skrzyni TC1 (gorna pow. Y = 62,0 mm)
'     ma 2 otwory przelotowe fi 11,0 mm w rozstawie 84,0 mm (X = 418 i 502 mm, Z = 488 mm),
'     dokladnie 98 mm przed sciana skrzyni TC1 (Z = 390 mm) i naprzeciw uszczelki EMC klapy!
'   - ASM-02 (Split-Core HFCT CH1 + stolik Omega): lewa polka wspornika ostoi (Y = 130,0 mm)
'     ma 2 otwory przelotowe fi 9,0 mm w rozstawie 80,0 mm (X = 110 mm, Z = 240 i 320 mm),
'     a dokladnie 86,0 mm wyzej (Y = 216,0 mm, Z = 280,0 mm) biegnie czarny kabel fi 18,0 mm!
'   - CH2 (Tasma miedziana bonding 25x4 mm): miedziany plaskownik z lewej strony skrzyni TC1
'     (X = 160..310 mm, Y = 305..330 mm, Z = 358..362 mm) gotowy pod drugi HFCT fi 32 mm!
' ==========================================================================================

Dim swApp As Object
Dim swModel As Object
Dim swSkMgr As Object
Dim swFeatMgr As Object

Dim planeFront As Object ' XY (Z=0, normal +Z)
Dim planeTop As Object   ' XZ (Y=0, normal +Y)
Dim planeRight As Object ' YZ (X=0, normal +X)

Const swEndCondBlind As Long = 0
Const swStartSketchPlane As Long = 0
Const swRefPlaneDist As Long = 8

Sub main()
    Set swApp = Application.SldWorks
    Set swModel = swApp.ActiveDoc

    ' Jesli nie ma otwartej Czesci (1 = swDocPART), utworz nowa Czesc automatycznie
    If swModel Is Nothing Then
        Dim defTpl As String
        defTpl = swApp.GetUserPreferenceStringValue(8) ' 8 = swDefaultTemplatePart
        If Len(defTpl) > 0 Then
            Set swModel = swApp.NewDocument(defTpl, 0, 0, 0)
        End If
    ElseIf swModel.GetType <> 1 Then
        Dim defTpl2 As String
        defTpl2 = swApp.GetUserPreferenceStringValue(8)
        If Len(defTpl2) > 0 Then
            Set swModel = swApp.NewDocument(defTpl2, 0, 0, 0)
        End If
    End If

    If swModel Is Nothing Then
        MsgBox "Najpierw otworz nowa pusta Czesc (Plik -> Nowy -> Czesc) i uruchom makro ponownie.", vbExclamation
        Exit Sub
    End If

    Set swSkMgr = swModel.SketchManager
    Set swFeatMgr = swModel.FeatureManager

    ' Znajdz 3 standardowe plaszczyzny niezaleznie od jezyka SolidWorks (PL / EN / DE)
    If Not FindBasePlanes() Then
        MsgBox "Nie znaleziono 3 bazowych plaszczyzn odniesienia w Czesci.", vbCritical
        Exit Sub
    End If

    swModel.ClearSelection2 True
    swSkMgr.DisplayWhenAdded = False

    Dim f As Object
    Dim i As Integer

    ' ======================================================================================
    ' 1. OSTOJA PODWOZIA WAGONU EZT (ciemny grafit stalowy: RGB 58, 64, 74)
    ' ======================================================================================
    ' Plyta podlogi wagonu (1000 x 600 x 20 mm na wysokosci Y = 490..510 mm)
    Set f = MakeBox(0, 490, 0, 1000, 510, 600, False)
    ColorBody f, 58, 64, 74

    ' Podluznica tylna i przednia ostoi (Y = 390..490 mm)
    Set f = MakeBox(0, 390, 40, 1000, 490, 100, True)
    Set f = MakeBox(0, 390, 480, 1000, 490, 540, True)

    ' Poprzecznica lewa ostoi (X = 60..160 mm, Y = 390..490 mm, Z = 100..480 mm)
    Set f = MakeBox(60, 390, 100, 160, 490, 480, True)

    ' Pionowy wieszak wspornika pod Twoj zestaw ASM-02 (HFCT CH1 + stolik Omega)
    Set f = MakeBox(85, 130, 208, 135, 390, 222, True)

    ' Pozioma polka montazowa (Y = 118..130 mm) Z 2 OTWORAMI FI 9,0 mm W ROZSTAWIE 80,0 mm!
    ' Srodki otworow: (X=110, Z=240) oraz (X=110, Z=320) -> dokladnie 86,0 mm pod osia kabla CH1!
    Set f = MakePlateWith2HolesY(65, 208, 155, 352, 118, 12, _
                                 110, 240, 110, 320, 4.5, True)

    ' 4 stalowe lapy wieszakowe podtrzymujace skrzynie TC1 (Y = 340..390 mm)
    Set f = MakeBox(335, 340, 110, 385, 390, 145, True)
    Set f = MakeBox(835, 340, 110, 885, 390, 145, True)
    Set f = MakeBox(335, 340, 340, 385, 390, 375, True)
    Set f = MakeBox(835, 340, 340, 885, 390, 375, True)
    ColorBody f, 58, 64, 74

    ' ======================================================================================
    ' 2. KONTENER PRZEKSZTALTNIKA TRAKCYJNEGO TC1 (jasne aluminium: RGB 186, 194, 204)
    '    Przednia sciana kontenera lezy dokladnie w Z = 390,0 mm!
    ' ======================================================================================
    ' Glowna skrzynia falownika (600 x 278 x 300 mm -> X=310..910, Y=62..340, Z=90..390)
    Set f = MakeBox(310, 62, 90, 910, 340, 390, False)
    ColorBody f, 186, 194, 204

    ' Dolny nieruchomy kolnierz ramy TC1 (Y = 50..62 mm, wystaje do Z = 525 mm)
    ' Z 2 OTWORAMI FI 11,0 mm W ROZSTAWIE 84,0 mm pod Twoja Plytka_Bazowa_316L (ASM-01)!
    ' Srodki otworow: (X=418, Z=488) oraz (X=502, Z=488) -> 98 mm przed sciana TC1 (Z=390)!
    Set f = MakePlateWith2HolesY(310, 90, 910, 525, 50, 12, _
                                 418, 488, 502, 488, 5.5, True)

    ' Sekcja radiatora chlodzacego IGBT/SiC po prawej stronie skrzyni (7 pionowych zeber)
    Dim fx1 As Double
    For i = 0 To 6
        fx1 = 755 + i * 21
        Set f = MakeBox(fx1, 84, 390, fx1 + 8, 316, 418, True)
    Next i
    ColorBody f, 186, 194, 204

    ' ======================================================================================
    ' 3. USZCZELKA EKRANUJACA EMC + KLAPA SERWISOWA TC1 (naprzeciwko sondy H CH3!)
    ' ======================================================================================
    ' Zloto-bursztynowa uszczelka przewodzaca EMC pod klapa (Z = 390..393 mm)
    Set f = MakeBox(435, 95, 390, 735, 305, 393, False)
    ColorBody f, 218, 158, 42

    ' Klapa serwisowa przykrecana (X = 441..729, Y = 101..299, Z = 393..399 mm)
    Set f = MakeBox(441, 101, 393, 729, 299, 399, False)
    ColorBody f, 156, 166, 178

    ' ======================================================================================
    ' 4. DLAWICE EKRANOWANE EMC M40 + WIAZKA KABLI SILNIKOWYCH CH1 (fi 18,0 mm)
    ' ======================================================================================
    ' Dlawica M40 z przodu skrzyni obok uchwytu Poka-Yoke (X=365, Y=136, Z=390..418)
    Set f = MakeCylZ(365, 136, 21, 390, 28, False)
    ColorBody f, 212, 218, 226

    ' 2 dlawice M40 (fi 44 mm) na lewej scianie skrzyni TC1 (X = 280..310 mm)
    Set f = MakeCylX(216, 280, 22, 280, 30, False)
    ColorBody f, 212, 218, 226

    Set f = MakeCylX(216, 175, 22, 280, 30, False)
    ColorBody f, 212, 218, 226

    ' Glowny przewod ekranowany / powrotny CH1 (fi 18,0 mm -> R = 9,0 mm!)
    ' Os dokladnie na Y = 216,0 mm, Z = 280,0 mm (86,0 mm nad polka Y = 130,0 mm!)
    Set f = MakeCylX(216, 280, 9, 0, 280, False)
    ColorBody f, 30, 33, 38

    ' Sasiedni przewod wiazki 3AC dla realizmu wizualnego (fi 18,0 mm w Z = 175 mm)
    Set f = MakeCylX(216, 175, 9, 0, 280, False)
    ColorBody f, 30, 33, 38

    ' ======================================================================================
    ' 5. MIEDZIANA TASMA WYROWNAWCZA BONDING CH2 (25 x 4 mm, kolor czystej miedzi - pod okno fi 32!)
    '    Laczy lewa sciane skrzyni TC1 (X=310) z poprzecznica ostoi (X=160)
    ' ======================================================================================
    Set f = MakeBox(160, 305, 358, 310, 330, 362, False)
    ColorBody f, 208, 118, 54

    ' Ukryj pomocnicze plaszczyzny konstrukcyjne w widoku 3D, zeby kadr do slajdu byl czysty
    On Error Resume Next
    swModel.SetUserPreferenceToggle 9, False ' 9 = swDisplayPlanes
    On Error GoTo 0

    swSkMgr.DisplayWhenAdded = True
    swModel.ClearSelection2 True
    swModel.EditRebuild3
    swModel.ShowNamedView2 "*Isometric", 7
    swModel.ViewZoomtofit2

    MsgBox "Gotowe! Wycinek podwozia EZT ze skrzynia TC1 zostal wygenerowany." & vbCrLf & vbCrLf & _
           "Zapisz ten plik jako Podwozie_EZT_TC1.SLDPRT i wstaw do Zlozenia:" & vbCrLf & _
           "1) ASM-01 (Poka-Yoke CH3) -> 2 otwory fi 11 w dolnym kolnierzu skrzyni TC1" & vbCrLf & _
           "2) ASM-02 (HFCT CH1 + Omega) -> 2 otwory fi 9 na polce pod czarnym kablem fi 18" & vbCrLf & _
           "3) Opcjonalnie 2. HFCT (CH2) -> na miedziana tasme bonding 25x4 mm!", vbInformation, "Railway EMC Fingerprint"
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

' Tworzy prostopadloscian [x1..x2, y1..y2, z1..z2] w mm (wszystkie wspolrzedne >= 0)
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

    Dim depthM As Double
    depthM = (z2 - z1) / 1000#

    Set MakeBox = swFeatMgr.FeatureExtrusion3(True, False, False, _
        swEndCondBlind, swEndCondBlind, depthM, 0#, _
        False, False, False, False, 0#, 0#, _
        False, False, False, False, _
        mergeBodies, True, True, _
        swStartSketchPlane, 0#, False)
End Function

' Tworzy pozioma plyte [x1..x2, z1..z2] od Y = yStart o grubosci thickY z 2 otworami przelotowymi!
' Uwaga: na planeTop (XZ, normal +Y) os lokalna x_sk = +X, os lokalna y_sk = -Z!
Private Function MakePlateWith2HolesY(x1 As Double, z1 As Double, x2 As Double, z2 As Double, _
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
    swSkMgr.CreateCircleByRadius hx2 / 1000#, -hz2 / 1000#, 0#, holeRadiusMm / 1000#
    swSkMgr.AddToDB = False
    swSkMgr.InsertSketch True

    SelectLastSketch

    Set MakePlateWith2HolesY = swFeatMgr.FeatureExtrusion3(True, False, False, _
        swEndCondBlind, swEndCondBlind, thickY / 1000#, 0#, _
        False, False, False, False, 0#, 0#, _
        False, False, False, False, _
        mergeBodies, True, True, _
        swStartSketchPlane, 0#, False)
End Function

' Tworzy walec wzdluz osi +Z (od Z = zStart o dlugosci lenMm) o srodku (cx, cy) i promieniu rMm
Private Function MakeCylZ(cx As Double, cy As Double, rMm As Double, _
                          zStart As Double, lenMm As Double, mergeBodies As Boolean) As Object
    Dim pl As Object
    Set pl = GetOffsetPlane(planeFront, zStart)

    swModel.ClearSelection2 True
    pl.Select2 False, 0
    swSkMgr.InsertSketch True
    swSkMgr.AddToDB = True
    swSkMgr.CreateCircleByRadius cx / 1000#, cy / 1000#, 0#, rMm / 1000#
    swSkMgr.AddToDB = False
    swSkMgr.InsertSketch True

    SelectLastSketch

    Set MakeCylZ = swFeatMgr.FeatureExtrusion3(True, False, False, _
        swEndCondBlind, swEndCondBlind, lenMm / 1000#, 0#, _
        False, False, False, False, 0#, 0#, _
        False, False, False, False, _
        mergeBodies, True, True, _
        swStartSketchPlane, 0#, False)
End Function

' Tworzy walec wzdluz osi +X (od X = xStart o dlugosci lenMm) o srodku (Y = cy, Z = cz) i promieniu rMm
' Uwaga: na planeRight (YZ, normal +X) os lokalna x_sk = -Z, os lokalna y_sk = +Y!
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

Private Sub ColorBody(feat As Object, r As Integer, g As Integer, b As Integer)
    On Error Resume Next
    If feat Is Nothing Then Exit Sub
    Dim mat(8) As Double
    mat(0) = r / 255#
    mat(1) = g / 255#
    mat(2) = b / 255#
    mat(3) = 0.65
    mat(4) = 0.75
    mat(5) = 0.35
    mat(6) = 0.3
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
