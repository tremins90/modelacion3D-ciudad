(event `Key|Z`
  (:`Pressed` (`self.Alternar`)))

(event `Key|Gamepad_DPad_Up`
  (:`Pressed` (`self.Alternar`)))

(event `self.ReceiveBeginPlay`
  (`KismetSystemLibrary.K2_SetTimer` self "Contar" 0.4 true))

(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (set `PostProcessComponent.BlendWeight` (`self.Ambiente`) (`KismetMathLibrary.FInterpTo` (`PostProcessComponent.BlendWeight` (`self.Ambiente`)) (select `bool` (`self.Activo`) :`false` 0.0 :`true` 1.0) DeltaSeconds 0.9)))

(fn `Alternar`
  (bind _cz (cast `/Game/LaSerena/Juego/BP_LS_Cazador` (`GameplayStatics.GetPlayerPawn` 0)))
  (if (not (`/Game/LaSerena/Juego/BP_LS_Cazador.Muerto` _cz))
    (if (`self.Activo`)
      (`self.Detener`)
      (`/Game/LaSerena/Juego/BP_LS_Cazador.Armar` _cz false)
      (`/Game/LaSerena/Juego/BP_LS_Cazador.Avisar` _cz "Amenaza terminada. Continúa el recorrido a pie" 5.0)
      (else
        (set `self.Activo` true)
        (set `self.Aparecidos` 0)
        (set `/Game/LaSerena/Juego/BP_LS_Cazador.ModoZombi` _cz true)
        (set `/Game/LaSerena/Juego/BP_LS_Cazador.Bajas` _cz 0)
        (set `/Game/LaSerena/Juego/BP_LS_Cazador.Cabezazos` _cz 0)
        (`/Game/LaSerena/Juego/BP_LS_Cazador.Armar` _cz true)
        (`/Game/LaSerena/Juego/BP_LS_Cazador.Avisar` _cz "¡Vienen zombis! Clic izquierdo dispara, derecho apunta, R recarga. Z para terminar" 7.0)
        (`GameplayStatics.PlaySound2D` "/Game/LaSerena/Juego/Sonidos/S_LS_Alarma.S_LS_Alarma" 0.35)
        (`KismetSystemLibrary.K2_SetTimer` self "Aparecer" 1.5 false)))))

(fn `Detener`
  (set `self.Activo` false)
  (`KismetSystemLibrary.K2_ClearTimer` self "Aparecer")
  (bind _todos (`GameplayStatics.GetAllActorsOfClass` "/Game/LaSerena/Juego/BP_LS_Zombi.BP_LS_Zombi_C"))
  (for z _todos
    (if (not (`/Game/LaSerena/Juego/BP_LS_Zombi.Muerto` z))
      (`/Game/LaSerena/Juego/BP_LS_Zombi.Caer` z)))
  (bind _cz (cast `/Game/LaSerena/Juego/BP_LS_Cazador` (`GameplayStatics.GetPlayerPawn` 0)))
  (set `/Game/LaSerena/Juego/BP_LS_Cazador.ModoZombi` _cz false))

(fn `Contar`
  (locals (Vivos :type Integer :default 0))
  (set `local.Vivos` 0)
  (bind _todos (`GameplayStatics.GetAllActorsOfClass` "/Game/LaSerena/Juego/BP_LS_Zombi.BP_LS_Zombi_C"))
  (for z _todos
    (if (not (`/Game/LaSerena/Juego/BP_LS_Zombi.Muerto` z))
      (set `local.Vivos` (+ (`local.Vivos`) 1))))
  (bind _cz (cast `/Game/LaSerena/Juego/BP_LS_Cazador` (`GameplayStatics.GetPlayerPawn` 0)))
  (set `/Game/LaSerena/Juego/BP_LS_Cazador.ZombisVivos` _cz (`local.Vivos`))
  (set `/Game/LaSerena/Juego/BP_LS_Cazador.Oleada` _cz (+ 1 (`KismetMathLibrary.Divide_IntInt` (`self.Aparecidos`) 10)))
  (if (and (`/Game/LaSerena/Juego/BP_LS_Cazador.Muerto` _cz) (<= (`self.ReviveEn`) 0.0))
    (set `self.ReviveEn` (+ (`GameplayStatics.GetTimeSeconds`) 5.0)))
  (if (and (> (`self.ReviveEn`) 0.0) (> (`GameplayStatics.GetTimeSeconds`) (`self.ReviveEn`)))
    (set `self.ReviveEn` 0.0)
    (`self.Detener`)
    (`/Game/LaSerena/Juego/BP_LS_Cazador.Revivir` _cz)))

(fn `Aparecer`
  (locals (Listo :type Boolean :default false))
  (bind _cz (cast `/Game/LaSerena/Juego/BP_LS_Cazador` (`GameplayStatics.GetPlayerPawn` 0)))
  (if (`self.Activo`)
    (if (and (not (`/Game/LaSerena/Juego/BP_LS_Cazador.Muerto` _cz)) (< (`/Game/LaSerena/Juego/BP_LS_Cazador.ZombisVivos` _cz) (`KismetMathLibrary.Min` 20 (+ 4 (`KismetMathLibrary.Divide_IntInt` (`self.Aparecidos`) 3)))))
      (set `local.Listo` false)
      (bind _pos (`Actor.K2_GetActorLocation` _cz :!pure false))
      (for i (range 0 10)
        (if (not (`local.Listo`))
          (bind _ang (`KismetMathLibrary.RandomFloatInRange` -1.0 1.0 :!pure false))
          (bind _yaw (+ (.yaw (`Pawn.GetControlRotation` _cz)) (* _ang (select `bool` (< (`self.Aparecidos`) 3) :`false` 180.0 :`true` 32.0))))
          (bind _r (`KismetMathLibrary.RandomFloatInRange` 1900.0 3600.0 :!pure false))
          (bind _pt (+ _pos (`KismetMathLibrary.Multiply_VectorFloat` (`KismetMathLibrary.GetForwardVector` (`KismetMathLibrary.MakeRotator` 0.0 0.0 _yaw)) _r)))
          (bind (_hit _ok) (`KismetSystemLibrary.LineTraceSingle` (+ _pt (0 0 6000)) (- _pt (0 0 500)) "TraceTypeQuery1" false (`|MakeArray`) "None" true))
          (bind (_bl _io _ti _di _lo _ip _no _in) (`GameplayStatics.BreakHitResult` _hit))
          (if (and _ok (< (`KismetMathLibrary.Abs` (- (.z _ip) (- (.z _pos) 90.0))) 190.0) (> (.z _in) 0.8))
            (bind _nuevo (`|SpawnActorFromClass` "/Game/LaSerena/Juego/BP_LS_Zombi.BP_LS_Zombi_C" (`KismetMathLibrary.MakeTransform` (+ _ip (0 0 96)) (`KismetMathLibrary.MakeRotator` 0.0 0.0 (+ _yaw 180.0)) (1 1 1)) "DontSpawnIfColliding" :`Velocidad` (`KismetMathLibrary.FMin` 430.0 (+ (`KismetMathLibrary.RandomFloatInRange` 110.0 210.0) (* 3.0 (`KismetMathLibrary.Conv_IntToDouble` (`self.Aparecidos`)))))))
            (if (`KismetSystemLibrary.IsValid` _nuevo)
              (set `local.Listo` true)
              (set `self.Aparecidos` (+ (`self.Aparecidos`) 1)))))))
    (`KismetSystemLibrary.K2_SetTimer` self "Aparecer" (`KismetMathLibrary.FMax` 1.1 (- 4.0 (* 0.07 (`KismetMathLibrary.Conv_IntToDouble` (`self.Aparecidos`))))) false)))
