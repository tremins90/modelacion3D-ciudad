(event `self.ReceiveBeginPlay`
  (`parent.ReceiveBeginPlay`)
  (`self.Colocar`)
  (`self.Avisar` "Paseo libre hasta el Faro.  F: subir a la moto   Z: enfrentar zombis" 10.0))

(event `Key|LeftMouseButton`
  (:`Pressed` (`self.Armar` true) (set `self.Disparando` true))
  (:`Released` (set `self.Disparando` false)))

(event `Key|Gamepad_RightTrigger`
  (:`Pressed` (`self.Armar` true) (set `self.Disparando` true))
  (:`Released` (set `self.Disparando` false)))

(event `Key|RightMouseButton`
  (:`Pressed` (`self.Armar` true) (set `self.Apuntando` true))
  (:`Released` (set `self.Apuntando` false)))

(event `Key|Gamepad_LeftTrigger`
  (:`Pressed` (`self.Armar` true) (set `self.Apuntando` true))
  (:`Released` (set `self.Apuntando` false)))

(event `Key|R`
  (:`Pressed` (`self.Recargar`)))

(event `Key|F`
  (:`Pressed` (`self.Alternar`)))

(event `Key|Gamepad_FaceButton_Top`
  (:`Pressed` (`self.Alternar`)))

(event `Key|H`
  (:`Pressed` (`self.Armar` (not (`self.Armado`)))))

(event `Key|LeftShift`
  (:`Pressed` (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`) 850.0))
  (:`Released` (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`) 450.0)))

(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (`self.Camara` DeltaSeconds)
  (if (`self.Montado`)
    (`self.Conducir` DeltaSeconds))
  (if (> (- (`GameplayStatics.GetTimeSeconds`) (`self.UltimoDisparo`)) 0.045)
    (`SceneComponent.SetVisibility` (`self.LuzDisparo`) false false)
    (`SceneComponent.SetVisibility` (`self.Destello`) false false)
    (`SceneComponent.SetVisibility` (`self.Traza`) false false))
  (if (and (`self.Disparando`) (`self.Armado`) (not (`self.Recargando`)) (not (`self.Muerto`)) (> (- (`GameplayStatics.GetTimeSeconds`) (`self.UltimoDisparo`)) 0.11))
    (`self.Disparar`))
  (if (and (not (`self.Muerto`)) (> (- (`GameplayStatics.GetTimeSeconds`) (`self.UltimoDano`)) 6.0))
    (set `self.Vida` (`KismetMathLibrary.FMin` 100.0 (+ (`self.Vida`) (* DeltaSeconds 8.0))))))

(event `self.ReceiveAnyDamage`
  (params (Damage) (DamageType) (InstigatedBy) (DamageCauser))
  (if (not (`self.Muerto`))
    (set `self.Vida` (`KismetMathLibrary.FMax` 0.0 (- (`self.Vida`) Damage)))
    (set `self.UltimoDano` (`GameplayStatics.GetTimeSeconds`))
    (`GameplayStatics.PlaySound2D` "/Game/LaSerena/Juego/Sonidos/S_LS_Golpe.S_LS_Golpe")
    (if (<= (`self.Vida`) 0.0)
      (if (`self.Montado`)
        (`self.Bajar`))
      (set `self.Muerto` true)
      (set `self.Disparando` false)
      (set `self.Apuntando` false)
      (`CharacterMovementComponent.DisableMovement` (`self.CharacterMovement`))
      (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Death/MM_Death_Back_01.MM_Death_Back_01" "DefaultSlot" 0.15 0.0 1.0 1 -1.0 0.0)
      (`KismetSystemLibrary.K2_SetTimer` self "Congelar" (- (`AnimSequenceBase.GetPlayLength` "/Game/Characters/Mannequins/Anims/Death/MM_Death_Back_01.MM_Death_Back_01") 0.12) false)
      (`self.Avisar` "Te alcanzaron. Vuelves al paseo en unos segundos" 4.5))))

(fn `Congelar`
  (set `SkeletalMeshComponent.bPauseAnims` (`self.Mesh`) true))

(fn `Avisar`
  (params (Texto :type String) (Segundos :type "Float (double-precision)"))
  (set `self.Mensaje` Texto)
  (set `self.MensajeHasta` (+ (`GameplayStatics.GetTimeSeconds`) Segundos)))

(fn `Revivir`
  (set `self.Muerto` false)
  (set `self.Vida` 100.0)
  (set `self.Balas` 30)
  (set `SkeletalMeshComponent.bPauseAnims` (`self.Mesh`) false)
  (`AnimInstance.Montage_Stop` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) 0.4 null)
  (`CharacterMovementComponent.SetMovementMode` (`self.CharacterMovement`) "MOVE_Walking" 0)
  (`self.Armar` false)
  (`self.Avisar` "Paseo libre. Presiona Z cuando quieras enfrentar zombis" 7.0))

(fn `Armar`
  (params (Si :type Boolean))
  (if (and (not (`self.Muerto`)) (not (`self.Montado`)) (xor Si (`self.Armado`)))
    (set `self.Armado` Si)
    (if (not Si)
      (set `self.Apuntando` false)
      (set `self.Disparando` false))
    (set `CharacterMovementComponent.bOrientRotationToMovement` (`self.CharacterMovement`) (not Si))
    (set `self.bUseControllerRotationYaw` Si)
    (`self.Colocar`)))

(fn `Colocar`
  (if (`self.Armado`)
    (`SkeletalMeshComponent.SetAnimInstanceClass` (`self.Mesh`) "/Game/LaSerena/Juego/ABP_LS_Cazador.ABP_LS_Cazador_C")
    (`SceneComponent.K2_AttachToComponent` (`self.Rifle`) (`self.Mesh`) "HandGrip_R" "SnapToTarget" "SnapToTarget" "KeepRelative" false)
    (else
      (`SkeletalMeshComponent.SetAnimInstanceClass` (`self.Mesh`) "/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed.ABP_Unarmed_C")
      (`SceneComponent.K2_AttachToComponent` (`self.Rifle`) (`self.Mesh`) "spine_04" "SnapToTarget" "SnapToTarget" "KeepRelative" false)
      (`SceneComponent.K2_SetRelativeLocationAndRotation` (`self.Rifle`) (2 -41 6) (struct :`Pitch` 24.7 :`Yaw` -69.0 :`Roll` 42.7) false false))))

(fn `Camara`
  (params (Delta :type "Float (double-precision)"))
  (`CameraComponent.SetFieldOfView` (`self.FollowCamera`) (`KismetMathLibrary.FInterpTo` (`CameraComponent.FieldOfView` (`self.FollowCamera`)) (select `bool` (`self.Apuntando`) :`false` (+ 88.0 (/ (`KismetMathLibrary.Abs` (`self.Rapidez`)) 190.0)) :`true` 55.0) Delta 6.0))
  (set `SpringArmComponent.TargetArmLength` (`self.CameraBoom`) (`KismetMathLibrary.FInterpTo` (`SpringArmComponent.TargetArmLength` (`self.CameraBoom`)) (select `bool` (`self.Armado`) :`false` (select `bool` (`self.Montado`) :`false` 360.0 :`true` (+ 430.0 (/ (`KismetMathLibrary.Abs` (`self.Rapidez`)) 26.0))) :`true` (select `bool` (`self.Apuntando`) :`false` 270.0 :`true` 165.0)) Delta 9.0))
  (set `SpringArmComponent.SocketOffset` (`self.CameraBoom`) (`KismetMathLibrary.VInterpTo` (`SpringArmComponent.SocketOffset` (`self.CameraBoom`)) (`KismetMathLibrary.MakeVector` 0.0 (select `bool` (`self.Armado`) :`false` 0.0 :`true` 62.0) (select `bool` (`self.Armado`) :`false` 35.0 :`true` 58.0)) Delta 9.0)))

(fn `Recargar`
  (if (and (< (`self.Balas`) 30) (not (`self.Recargando`)) (not (`self.Muerto`)) (not (`self.Montado`)))
    (`self.Armar` true)
    (set `self.Recargando` true)
    (`GameplayStatics.PlaySoundAtLocation` "/Game/LaSerena/Juego/Sonidos/S_LS_Recarga.S_LS_Recarga" (`self.K2_GetActorLocation`))
    (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Rifle/MM_Rifle_Reload.MM_Rifle_Reload" "DefaultSlot" 0.15 0.2 1.3 1 -1.0 0.0)
    (`KismetSystemLibrary.K2_SetTimer` self "FinRecarga" 1.6 false)))

(fn `FinRecarga`
  (set `self.Recargando` false)
  (set `self.Balas` 30))

; ---------------------------------------------------------------- moto
(fn `Alternar`
  (if (not (`self.Muerto`))
    (if (`self.Montado`)
      (if (< (`KismetMathLibrary.Abs` (`self.Rapidez`)) 500.0)
        (`self.Bajar`)
        (else
          (`self.Avisar` "Frena antes de bajarte" 2.0)))
      (else
        (`self.Subir`)))))

(fn `Subir`
  (`self.Armar` false)
  (set `self.Recargando` false)
  (set `self.Moto` (cast `/Game/LaSerena/Juego/BP_LS_Moto` (`GameplayStatics.GetActorOfClass` "/Game/LaSerena/Juego/BP_LS_Moto.BP_LS_Moto_C")))
  (if (not (`KismetSystemLibrary.IsValid` (`self.Moto`)))
    (set `self.Moto` (`|SpawnActorFromClass` "/Game/LaSerena/Juego/BP_LS_Moto.BP_LS_Moto_C" (`KismetMathLibrary.MakeTransform` (`self.K2_GetActorLocation`) (struct) (1 1 1)) "AlwaysSpawn")))
  (`Actor.SetActorEnableCollision` (`self.Moto`) false)
  ; Si la moto está al lado uno se sube donde está; si quedó lejos, llega hasta el jugador
  (if (< (`self.GetDistanceTo` (`self.Moto`)) 450.0)
    (bind _yaw (`KismetMathLibrary.BreakRotator` (`Actor.K2_GetActorRotation` (`self.Moto`)) :!out Yaw))
    (`self.K2_SetActorLocationAndRotation` (+ (`Actor.K2_GetActorLocation` (`self.Moto`)) (`KismetMathLibrary.MakeVector` 0.0 0.0 93.0)) (`KismetMathLibrary.MakeRotator` 0.0 0.0 _yaw) false false))
  (set `self.Montado` true)
  (set `self.Rapidez` 0.0)
  (set `self.Giro` 0.0)
  (set `self.Inclina` 0.0)
  (`Controller.SetIgnoreMoveInput` (`self.GetController`) true)
  (set `Character.JumpMaxCount` self 0)
  (set `CharacterMovementComponent.bOrientRotationToMovement` (`self.CharacterMovement`) false)
  (set `CharacterMovementComponent.MaxAcceleration` (`self.CharacterMovement`) 12000.0)
  (`Actor.K2_AttachToComponent` (`self.Moto`) (`self.CapsuleComponent`) "None" "SnapToTarget" "SnapToTarget" "KeepWorld" false)
  (`Actor.K2_SetActorRelativeLocation` (`self.Moto`) (0 0 -92) false false)
  (`SceneComponent.K2_SetRelativeLocation` (`self.Mesh`) (0 0 -92) false false)
  (`SkeletalMeshComponent.PlayAnimation` (`self.Mesh`) "/Game/LaSerena/Juego/AN_LS_Moto.AN_LS_Moto" true)
  (`ActorComponent.SetActive` (`/Game/LaSerena/Juego/BP_LS_Moto.Motor` (`self.Moto`)) true true)
  (`SceneComponent.SetVisibility` (`/Game/LaSerena/Juego/BP_LS_Moto.Faro` (`self.Moto`)) true false)
  (`self.Avisar` "W acelera   S frena   A y D doblan   F bajarse" 6.0))

(fn `Bajar`
  (set `self.Montado` false)
  (set `self.Rapidez` 0.0)
  (`Actor.K2_DetachFromActor` (`self.Moto`) "KeepWorld" "KeepWorld" "KeepWorld")
  (`SceneComponent.K2_SetRelativeRotation` (`/Game/LaSerena/Juego/BP_LS_Moto.Eje` (`self.Moto`)) (struct :`Pitch` 0 :`Yaw` 0 :`Roll` -9) false false)
  (`ActorComponent.SetActive` (`/Game/LaSerena/Juego/BP_LS_Moto.Motor` (`self.Moto`)) false false)
  (`SceneComponent.SetVisibility` (`/Game/LaSerena/Juego/BP_LS_Moto.Faro` (`self.Moto`)) false false)
  (`self.K2_SetActorLocation` (- (`self.K2_GetActorLocation`) (`KismetMathLibrary.Multiply_VectorFloat` (`self.GetActorRightVector`) 95.0)) true false)
  (`Actor.SetActorEnableCollision` (`self.Moto`) true)
  (`Controller.SetIgnoreMoveInput` (`self.GetController`) false)
  (set `Character.JumpMaxCount` self 1)
  (set `CharacterMovementComponent.bOrientRotationToMovement` (`self.CharacterMovement`) true)
  (set `CharacterMovementComponent.MaxAcceleration` (`self.CharacterMovement`) 1500.0)
  (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`) 450.0)
  (`SceneComponent.K2_SetRelativeLocationAndRotation` (`self.Mesh`) (0 0 -89) (struct :`Pitch` 0 :`Yaw` -90 :`Roll` 0) false false)
  (`self.Colocar`))

(fn `Tecla`
  (params (K1 :type "Key Structure") (K2 :type "Key Structure"))
  (returns (R :type "Float (double-precision)"))
  (bind _pc (`GameplayStatics.GetPlayerController` 0))
  (return (select `bool` (or (`PlayerController.IsInputKeyDown` _pc K1) (`PlayerController.IsInputKeyDown` _pc K2)) :`false` 0.0 :`true` 1.0)))

(fn `Conducir`
  (params (Delta :type "Float (double-precision)"))
  (bind _pc (`GameplayStatics.GetPlayerController` 0))
  (bind _gas (`KismetMathLibrary.FClamp` (+ (`self.Tecla` "W" "Up") (`PlayerController.GetInputAnalogKeyState` _pc "Gamepad_RightTriggerAxis")) 0.0 1.0))
  (bind _freno (`KismetMathLibrary.FClamp` (+ (`self.Tecla` "S" "Down") (`PlayerController.GetInputAnalogKeyState` _pc "Gamepad_LeftTriggerAxis")) 0.0 1.0))
  (bind _dobla (`KismetMathLibrary.FClamp` (+ (- (`self.Tecla` "D" "Right") (`self.Tecla` "A" "Left")) (`PlayerController.GetInputAnalogKeyState` _pc "Gamepad_LeftX")) -1.0 1.0))
  ; Un choque baja la rapidez a la que de verdad se avanza
  (bind _real (`KismetMathLibrary.VSize` (`self.GetVelocity`)))
  (set `self.Rapidez` (`KismetMathLibrary.FClamp` (`self.Rapidez`) (- -300.0 _real) (+ _real 300.0)))
  (set `self.Rapidez` (`KismetMathLibrary.FClamp` (+ (`self.Rapidez`) (* Delta (- (* _gas 950.0 (- 1.0 (/ (`self.Rapidez`) 2700.0))) (* _freno (select `bool` (> (`self.Rapidez`) 0.0) :`false` 400.0 :`true` 1700.0))))) -260.0 2600.0))
  (if (and (< _gas 0.05) (< _freno 0.05))
    (set `self.Rapidez` (`KismetMathLibrary.FInterpTo_Constant` (`self.Rapidez`) 0.0 Delta 260.0)))
  (bind _v (`KismetMathLibrary.Abs` (`self.Rapidez`)))
  (set `self.Giro` (`KismetMathLibrary.FInterpTo` (`self.Giro`) _dobla Delta 5.0))
  (bind _dy (* Delta (`self.Giro`) (`KismetMathLibrary.FClamp` (/ (`self.Rapidez`) 350.0) -1.0 1.0) (`KismetMathLibrary.Lerp` 105.0 34.0 (/ _v 2600.0))))
  (`self.K2_AddActorWorldRotation` (`KismetMathLibrary.MakeRotator` 0.0 0.0 _dy) false false)
  (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`) _v)
  (if (> _v 5.0)
    (`self.AddMovementInput` (`self.GetActorForwardVector`) (`KismetMathLibrary.SignOfFloat` (`self.Rapidez`)) true))
  ; Inclinación del conductor y la moto, ruedas y motor
  (set `self.Inclina` (`KismetMathLibrary.FInterpTo` (`self.Inclina`) (* (`self.Giro`) 34.0 (`KismetMathLibrary.FClamp` (/ _v 1500.0) 0.0 1.0)) Delta 6.0))
  (`SceneComponent.K2_SetRelativeRotation` (`self.Mesh`) (`KismetMathLibrary.ComposeRotators` (struct :`Pitch` 0 :`Yaw` -90 :`Roll` 0) (`KismetMathLibrary.MakeRotator` (`self.Inclina`) 0.0 0.0)) false false)
  (`SceneComponent.K2_SetRelativeRotation` (`/Game/LaSerena/Juego/BP_LS_Moto.Eje` (`self.Moto`)) (`KismetMathLibrary.MakeRotator` (`self.Inclina`) 0.0 0.0) false false)
  (bind _rueda (`KismetMathLibrary.MakeRotator` 0.0 (* Delta (`self.Rapidez`) -1.848) 0.0))
  (`SceneComponent.K2_AddLocalRotation` (`/Game/LaSerena/Juego/BP_LS_Moto.RuedaD` (`self.Moto`)) _rueda false false)
  (`SceneComponent.K2_AddLocalRotation` (`/Game/LaSerena/Juego/BP_LS_Moto.RuedaT` (`self.Moto`)) _rueda false false)
  (bind _marcha (`KismetMathLibrary.Fraction` (/ _v 560.0)))
  (`AudioComponent.SetPitchMultiplier` (`/Game/LaSerena/Juego/BP_LS_Moto.Motor` (`self.Moto`)) (`KismetMathLibrary.FInterpTo` (`AudioComponent.PitchMultiplier` (`/Game/LaSerena/Juego/BP_LS_Moto.Motor` (`self.Moto`))) (+ 0.8 (* _marcha 0.65) (/ _v 3600.0) (* _gas 0.2)) Delta 9.0))
  ; La cámara acompaña la curva y vuelve sola atrás de la moto
  (bind _cr (`self.GetControlRotation`))
  (bind (_r _p _y) (`KismetMathLibrary.BreakRotator` _cr))
  (bind (_ar _ap _ay) (`KismetMathLibrary.BreakRotator` (`self.K2_GetActorRotation`)))
  (`Controller.SetControlRotation` (`self.GetController`) (`KismetMathLibrary.RInterpTo` (`KismetMathLibrary.MakeRotator` 0.0 _p (+ _y _dy)) (`KismetMathLibrary.MakeRotator` 0.0 -8.0 _ay) Delta (`KismetMathLibrary.FClamp` (/ _v 700.0) 0.001 1.6)))
  ; Atropello
  (if (and (> _v 550.0) (`self.ModoZombi`))
    (for _z (`GameplayStatics.GetAllActorsWithTag` "Zombi")
      (if (< (`KismetMathLibrary.Vector_Distance` (`Actor.K2_GetActorLocation` _z) (+ (`self.K2_GetActorLocation`) (`KismetMathLibrary.Multiply_VectorFloat` (`self.GetActorForwardVector`) 90.0))) 150.0)
        (bind (_golpe _toca) (`KismetSystemLibrary.LineTraceSingle` (`self.K2_GetActorLocation`) (`Actor.K2_GetActorLocation` _z) "TraceTypeQuery1" false (`|MakeArray`) "None" true))
        (`GameplayStatics.ApplyPointDamage` _z 500.0 (`self.GetActorForwardVector`) _golpe (`self.GetController`) self "/Script/Engine.DamageType")))))

; A quemarropa la mira, corrida al hombro, pasa por el lado del zombi: se prueba frente al pecho
(fn `Cerca`
  (params (Hacia :type "Vector Structure"))
  (bind _pecho (+ (`self.K2_GetActorLocation`) (`KismetMathLibrary.MakeVector` 0.0 0.0 35.0)))
  (bind (_hit _ok) (`KismetSystemLibrary.SphereTraceSingle` _pecho (+ _pecho (`KismetMathLibrary.Multiply_VectorFloat` Hacia 230.0)) 38.0 "TraceTypeQuery1" false (`|MakeArray`) "None" true))
  (bind (_bl _io _ti _di _lo _ip _no _in _pm _actor) (`GameplayStatics.BreakHitResult` _hit))
  (if _ok
    (if (`Actor.ActorHasTag` _actor "Zombi")
      (set `self.UltimoAcierto` (`GameplayStatics.GetTimeSeconds`))
      (`GameplayStatics.ApplyPointDamage` _actor 34.0 Hacia _hit (`self.GetController`) self "/Script/Engine.DamageType")
      (`|SpawnActorFromClass` "/Game/LaSerena/Juego/BP_LS_Sangre.BP_LS_Sangre_C" (`KismetMathLibrary.MakeTransform` _ip (`KismetMathLibrary.MakeRotFromX` _in) (1 1 1)) "AlwaysSpawn"))))

(fn `Disparar`
  (set `self.UltimoDisparo` (`GameplayStatics.GetTimeSeconds`))
  (if (<= (`self.Balas`) 0)
    (`GameplayStatics.PlaySound2D` "/Game/LaSerena/Juego/Sonidos/S_LS_Seco.S_LS_Seco")
    (`self.Recargar`)
    (else
      (set `self.Balas` (- (`self.Balas`) 1))
      (`GameplayStatics.PlaySoundAtLocation` "/Game/Weapons/GrenadeLauncher/Audio/FirstPersonTemplateWeaponFire02.FirstPersonTemplateWeaponFire02" (`self.K2_GetActorLocation`) (struct) 0.45 (`KismetMathLibrary.RandomFloatInRange` 1.25 1.4))
      (`SceneComponent.SetVisibility` (`self.LuzDisparo`) true false)
      (`SceneComponent.SetVisibility` (`self.Destello`) true false)
      (`self.AddControllerPitchInput` (`KismetMathLibrary.RandomFloatInRange` -0.16 -0.07))
      (`self.AddControllerYawInput` (`KismetMathLibrary.RandomFloatInRange` -0.07 0.07))
      (bind _cam (`SceneComponent.K2_GetComponentLocation` (`self.FollowCamera`)))
      (bind _dir (`KismetMathLibrary.RandomUnitVectorInConeInDegrees` (`SceneComponent.GetForwardVector` (`self.FollowCamera`)) (select `bool` (`self.Apuntando`) :`false` 1.1 :`true` 0.25) :!pure false))
      (bind _ini (+ _cam (`KismetMathLibrary.Multiply_VectorFloat` _dir (- (`SpringArmComponent.TargetArmLength` (`self.CameraBoom`)) 45.0))))
      (bind (_hit _ok) (`KismetSystemLibrary.LineTraceSingle` _ini (+ _cam (`KismetMathLibrary.Multiply_VectorFloat` _dir 20000.0)) "TraceTypeQuery1" false (`|MakeArray`) "None" true))
      (bind (_bl _io _ti _di _lo _ip _no _in _pm _actor) (`GameplayStatics.BreakHitResult` _hit))
      (bind _boca (`SceneComponent.GetSocketLocation` (`self.Rifle`) "Muzzle"))
      (bind _fin (select `bool` _ok :`false` (+ _cam (`KismetMathLibrary.Multiply_VectorFloat` _dir 20000.0)) :`true` _ip))
      (`SceneComponent.K2_SetWorldLocationAndRotation` (`self.Traza`) (`KismetMathLibrary.Multiply_VectorFloat` (+ _boca _fin) 0.5) (`KismetMathLibrary.MakeRotFromZ` (- _fin _boca)) false false)
      (`SceneComponent.SetWorldScale3D` (`self.Traza`) (`KismetMathLibrary.MakeVector` 0.012 0.012 (/ (`KismetMathLibrary.Vector_Distance` _boca _fin) 100.0)))
      (`SceneComponent.SetVisibility` (`self.Traza`) true false)
      (if _ok
        (if (`Actor.ActorHasTag` _actor "Zombi")
          (set `self.UltimoAcierto` (`GameplayStatics.GetTimeSeconds`))
          (`GameplayStatics.ApplyPointDamage` _actor 34.0 _dir _hit (`self.GetController`) self "/Script/Engine.DamageType")
          (`|SpawnActorFromClass` "/Game/LaSerena/Juego/BP_LS_Sangre.BP_LS_Sangre_C" (`KismetMathLibrary.MakeTransform` _ip (`KismetMathLibrary.MakeRotFromX` _in) (1 1 1)) "AlwaysSpawn")
          (else
            (`|SpawnActorFromClass` "/Game/LaSerena/Juego/BP_LS_Polvo.BP_LS_Polvo_C" (`KismetMathLibrary.MakeTransform` _ip (`KismetMathLibrary.MakeRotFromX` _in) (1 1 1)) "AlwaysSpawn")
            (`self.Cerca` _dir)))
        (else
          (`self.Cerca` _dir))))))
