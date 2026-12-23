(event `self.ReceiveDrawHUD`
  (params (SizeX) (SizeY))
  (bind _cz (cast `/Game/LaSerena/Juego/BP_LS_Cazador` (`self.GetOwningPawn`)))
  (bind _an (`KismetMathLibrary.Conv_IntToDouble` SizeX))
  (bind _al (`KismetMathLibrary.Conv_IntToDouble` SizeY))
  (bind _e (`KismetMathLibrary.Divide_DoubleDouble` _al 1080.0))
  (bind _ahora (`GameplayStatics.GetTimeSeconds`))
  (bind _cx (`KismetMathLibrary.Multiply_DoubleDouble` _an 0.5))
  (bind _cy (`KismetMathLibrary.Multiply_DoubleDouble` _al 0.5))
  ; Daño recibido
  (if (< (- _ahora (`/Game/LaSerena/Juego/BP_LS_Cazador.UltimoDano` _cz)) 0.45)
    (`self.DrawRect` (`KismetMathLibrary.MakeColor` 0.5 0.0 0.0 (* 0.5 (- 0.45 (- _ahora (`/Game/LaSerena/Juego/BP_LS_Cazador.UltimoDano` _cz))))) 0.0 0.0 _an _al))
  ; Mira
  (if (`/Game/LaSerena/Juego/BP_LS_Cazador.Armado` _cz)
    (bind _sep (* _e (select `bool` (`/Game/LaSerena/Juego/BP_LS_Cazador.Apuntando` _cz) :`false` 13.0 :`true` 5.0)))
    (bind _lar (* _e 11.0))
    (bind _cm (select `bool` (< (- _ahora (`/Game/LaSerena/Juego/BP_LS_Cazador.UltimoAcierto` _cz)) 0.13) :`false` (struct :`R` 1 :`G` 1 :`B` 1 :`A` 0.9) :`true` (struct :`R` 1 :`G` 0.08 :`B` 0.05 :`A` 1) :!type "LinearColor Structure"))
    (bind _g (* _e 1.5))
    (bind _b (* _e 1.5))
    (bind _negro (`KismetMathLibrary.MakeColor` 0.0 0.0 0.0 0.7))
    (`self.DrawRect` _negro (- (- _cx _sep _lar) _b) (- (- _cy _g) _b) (+ _lar (* _b 2.0)) (+ (* _g 2.0) (* _b 2.0)))
    (`self.DrawRect` _negro (- (+ _cx _sep) _b) (- (- _cy _g) _b) (+ _lar (* _b 2.0)) (+ (* _g 2.0) (* _b 2.0)))
    (`self.DrawRect` _negro (- (- _cx _g) _b) (- (- _cy _sep _lar) _b) (+ (* _g 2.0) (* _b 2.0)) (+ _lar (* _b 2.0)))
    (`self.DrawRect` _negro (- (- _cx _g) _b) (- (+ _cy _sep) _b) (+ (* _g 2.0) (* _b 2.0)) (+ _lar (* _b 2.0)))
    (`self.DrawRect` _negro (- (- _cx _g) _b) (- (- _cy _g) _b) (+ (* _g 2.0) (* _b 2.0)) (+ (* _g 2.0) (* _b 2.0)))
    (`self.DrawRect` _cm (- _cx _sep _lar) (- _cy _g) _lar (* _g 2.0))
    (`self.DrawRect` _cm (+ _cx _sep) (- _cy _g) _lar (* _g 2.0))
    (`self.DrawRect` _cm (- _cx _g) (- _cy _sep _lar) (* _g 2.0) _lar)
    (`self.DrawRect` _cm (- _cx _g) (+ _cy _sep) (* _g 2.0) _lar)
    (`self.DrawRect` _cm (- _cx _g) (- _cy _g) (* _g 2.0) (* _g 2.0))
    ; Vida y munición
    (`self.DrawRect` (struct :`R` 0 :`G` 0 :`B` 0 :`A` 0.45) (* _e 48.0) (- _al (* _e 74.0)) (* _e 320.0) (* _e 22.0))
    (`self.DrawRect` (`KismetMathLibrary.LinearColorLerp` (struct :`R` 0.8 :`G` 0.05 :`B` 0.03 :`A` 0.95) (struct :`R` 0.25 :`G` 0.7 :`B` 0.25 :`A` 0.95) (/ (`/Game/LaSerena/Juego/BP_LS_Cazador.Vida` _cz) 100.0)) (* _e 51.0) (- _al (* _e 71.0)) (* _e 3.14 (`/Game/LaSerena/Juego/BP_LS_Cazador.Vida` _cz)) (* _e 16.0))
    (`self.Texto` "VIDA" 48.0 104.0 0.62 0 _e _an _al 0.85)
    (`self.Texto` (select `bool` (`/Game/LaSerena/Juego/BP_LS_Cazador.Recargando` _cz) :`false` (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Conv_IntToString` (`/Game/LaSerena/Juego/BP_LS_Cazador.Balas` _cz)) " / 30") :`true` "RECARGANDO") 48.0 92.0 1.25 2 _e _an _al 1.0))
  ; Velocímetro
  (if (`/Game/LaSerena/Juego/BP_LS_Cazador.Montado` _cz)
    (`self.Texto` (`KismetStringLibrary.Conv_IntToString` (`KismetMathLibrary.FTrunc` (* 0.036 (`KismetMathLibrary.Abs` (`/Game/LaSerena/Juego/BP_LS_Cazador.Rapidez` _cz))))) 112.0 104.0 1.7 2 _e _an _al 1.0)
    (`self.Texto` "km/h" 48.0 84.0 0.62 2 _e _an _al 0.85))
  ; Estado del modo zombi, o distancia al Faro durante el paseo
  (if (`/Game/LaSerena/Juego/BP_LS_Cazador.ModoZombi` _cz)
    (`self.Texto` (`KismetStringLibrary.Concat_StrStr` "OLEADA " (`KismetStringLibrary.Conv_IntToString` (`/Game/LaSerena/Juego/BP_LS_Cazador.Oleada` _cz))) 0.0 -34.0 1.1 1 _e _an _al 1.0)
    (`self.Texto` (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Concat_StrStr` "Bajas " (`KismetStringLibrary.Conv_IntToString` (`/Game/LaSerena/Juego/BP_LS_Cazador.Bajas` _cz))) (`KismetStringLibrary.Concat_StrStr` "   A la cabeza " (`KismetStringLibrary.Conv_IntToString` (`/Game/LaSerena/Juego/BP_LS_Cazador.Cabezazos` _cz)))) (`KismetStringLibrary.Concat_StrStr` "   Cerca " (`KismetStringLibrary.Conv_IntToString` (`/Game/LaSerena/Juego/BP_LS_Cazador.ZombisVivos` _cz)))) 0.0 -76.0 0.68 1 _e _an _al 0.9)
    (else
      (bind _dist (`KismetMathLibrary.FTrunc` (/ (`KismetMathLibrary.Vector_Distance2D` (`Actor.K2_GetActorLocation` _cz) (232780 3250 0)) 100.0)))
      (`self.Texto` (select `bool` (< _dist 45) :`false` (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Concat_StrStr` "Faro Monumental a " (`KismetStringLibrary.Conv_IntToString` _dist)) " m") :`true` "Faro Monumental de La Serena") 0.0 -34.0 0.72 1 _e _an _al 0.85)))
  ; Mensajes
  (if (< _ahora (`/Game/LaSerena/Juego/BP_LS_Cazador.MensajeHasta` _cz))
    (`self.Texto` (`/Game/LaSerena/Juego/BP_LS_Cazador.Mensaje` _cz) 0.0 190.0 0.85 1 _e _an _al (`KismetMathLibrary.FClamp` (- (`/Game/LaSerena/Juego/BP_LS_Cazador.MensajeHasta` _cz) _ahora) 0.0 1.0))))

(fn `Texto`
  (params (Cadena :type String) (X :type "Float (double-precision)") (DesdeAbajo :type "Float (double-precision)") (Tam :type "Float (double-precision)") (Alineado :type Integer) (E :type "Float (double-precision)") (AnchoP :type "Float (double-precision)") (AltoP :type "Float (double-precision)") (Alfa :type "Float (double-precision)"))
  ; Alineado: 0 izquierda, 1 centro, 2 derecha. Medidas pensadas para 1080p
  (bind (_w _h) (`self.GetTextSize` Cadena "/Engine/EngineFonts/RobotoDistanceField.RobotoDistanceField" (* Tam E)))
  (bind _px (select `int` Alineado :`0` (* X E) :`1` (- (* AnchoP 0.5) (* _w 0.5)) :`2` (- AnchoP (* X E) _w) :!type "Float (double-precision)"))
  (bind _py (select `bool` (< DesdeAbajo 0.0) :`false` (- AltoP (* DesdeAbajo E)) :`true` (* DesdeAbajo E -1.0)))
  (`self.DrawText` Cadena (`KismetMathLibrary.MakeColor` 0.0 0.0 0.0 (* Alfa 0.75)) (+ _px (* E 2.0)) (+ _py (* E 2.0)) "/Engine/EngineFonts/RobotoDistanceField.RobotoDistanceField" (* Tam E) false)
  (`self.DrawText` Cadena (`KismetMathLibrary.MakeColor` 1.0 0.96 0.88 Alfa) _px _py "/Engine/EngineFonts/RobotoDistanceField.RobotoDistanceField" (* Tam E) false))
