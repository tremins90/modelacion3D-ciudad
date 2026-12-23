(event `self.ReceiveBeginPlay`
  (bind _cual (`KismetMathLibrary.RandomIntegerInRange` 0 2 :!pure false))
  (`SkeletalMeshComponent.SetSkeletalMeshAsset` (`self.Mesh`) (select `int` _cual :`0` "/Game/LaSerena/Personajes/Mallas/SK_LS_Zombi_Oficina.SK_LS_Zombi_Oficina" :`1` "/Game/LaSerena/Personajes/Mallas/SK_LS_Zombi_Turista.SK_LS_Zombi_Turista" :`2` "/Game/LaSerena/Personajes/Mallas/SK_LS_Zombi_Vecina.SK_LS_Zombi_Vecina" :!type "SkeletalMesh Object Reference"))
  (set `self.Lado` (select `bool` (`KismetMathLibrary.RandomBool`) :`false` -1.0 :`true` 1.0))
  (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`) (`self.Velocidad`))
  (set `self.UltimaPos` (`self.K2_GetActorLocation`))
  (set `self.ProximoGemido` (+ (`GameplayStatics.GetTimeSeconds`) (`KismetMathLibrary.RandomFloatInRange` 0.5 5.0)))
  (`KismetSystemLibrary.K2_SetTimer` self "Pensar" 0.2 true)
  (`KismetSystemLibrary.K2_SetTimer` self "Revisar" 2.0 true))

(event `self.ReceiveTick`
  (params (DeltaSeconds))
  ; La distancia se mira en cada cuadro: Pensar corre cada 0,2 s y se pasaba de largo hasta chocar
  (bind _p (`GameplayStatics.GetPlayerPawn` 0))
  (if (and (not (`self.Muerto`)) (`KismetSystemLibrary.IsValid` _p))
    (if (> (`self.GetDistanceTo` _p) 150.0)
      (`self.AddMovementInput` (`self.Direccion`) 1.0 false))))

(event `self.ReceivePointDamage`
  (params (Damage) (DamageType) (HitLocation) (HitNormal) (HitComponent) (BoneName) (ShotFromDirection) (InstigatedBy) (DamageCauser) (HitInfo))
  (if (not (`self.Muerto`))
    (bind _cabeza (or (`KismetMathLibrary.EqualEqual_NameName` BoneName "head") (`KismetMathLibrary.EqualEqual_NameName` BoneName "neck_01") (`KismetMathLibrary.EqualEqual_NameName` BoneName "neck_02")))
    (set `self.Vida` (- (`self.Vida`) (* Damage (select `bool` _cabeza :`false` 1.0 :`true` 5.0))))
    (if (<= (`self.Vida`) 0.0)
      (`self.Caer`)
      (`PrimitiveComponent.AddImpulse` (`self.Mesh`) (`KismetMathLibrary.Multiply_VectorFloat` ShotFromDirection 9000.0) BoneName false)
      (bind _cz (cast `/Game/LaSerena/Juego/BP_LS_Cazador` DamageCauser))
      (set `/Game/LaSerena/Juego/BP_LS_Cazador.Bajas` _cz (+ (`/Game/LaSerena/Juego/BP_LS_Cazador.Bajas` _cz) 1))
      (if _cabeza
        (set `/Game/LaSerena/Juego/BP_LS_Cazador.Cabezazos` _cz (+ (`/Game/LaSerena/Juego/BP_LS_Cazador.Cabezazos` _cz) 1))))))

(fn `Caer`
  (set `self.Muerto` true)
  (`KismetSystemLibrary.K2_ClearTimer` self "Pensar")
  (`KismetSystemLibrary.K2_ClearTimer` self "Revisar")
  (`GameplayStatics.PlaySoundAtLocation` "/Game/LaSerena/Juego/Sonidos/S_LS_Zombi_Muere.S_LS_Zombi_Muere" (`self.K2_GetActorLocation`) (struct) 0.7 (`KismetMathLibrary.RandomFloatInRange` 0.85 1.15) 0.0 "/Game/LaSerena/Juego/Sonidos/SA_LS_Zombi.SA_LS_Zombi")
  (`CharacterMovementComponent.DisableMovement` (`self.CharacterMovement`))
  (`PrimitiveComponent.SetCollisionEnabled` (`self.CapsuleComponent`) "NoCollision")
  (`PrimitiveComponent.SetCollisionProfileName` (`self.Mesh`) "Ragdoll" true)
  (`PrimitiveComponent.SetSimulatePhysics` (`self.Mesh`) true)
  (`self.SetLifeSpan` 9.0))

(fn `Atacar`
  (set `self.UltimoAtaque` (`GameplayStatics.GetTimeSeconds`))
  (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) (select `bool` (`KismetMathLibrary.RandomBool`) :`false` "/Game/Characters/Mannequins/Anims/Unarmed/Attack/MM_Attack_01.MM_Attack_01" :`true` "/Game/Characters/Mannequins/Anims/Unarmed/Attack/MM_Attack_02.MM_Attack_02" :!type "AnimSequenceBase Object Reference") "DefaultSlot" 0.15 0.25 0.8 1 -1.0 0.0)
  (`KismetSystemLibrary.K2_SetTimer` self "Golpear" 0.45 false))

(fn `Golpear`
  (bind _p (`GameplayStatics.GetPlayerPawn` 0))
  (if (and (not (`self.Muerto`)) (`KismetSystemLibrary.IsValid` _p))
    (if (< (`self.GetDistanceTo` _p) 190.0)
      (`GameplayStatics.ApplyDamage` _p 9.0 null self "/Script/Engine.DamageType"))))

(fn `Revisar`
  (bind _p (`GameplayStatics.GetPlayerPawn` 0))
  (if (`KismetSystemLibrary.IsValid` _p)
    (bind _d (`self.GetDistanceTo` _p :!pure false))
    (if (and (> _d 300.0) (< (`KismetMathLibrary.Vector_Distance` (`self.UltimaPos`) (`self.K2_GetActorLocation`)) 60.0))
      (set `self.Atascos` (+ (`self.Atascos`) 1))
      (set `self.Lado` (* (`self.Lado`) -1.0))
      (`self.Jump`)
      (else
        (set `self.Atascos` 0)))
    (set `self.UltimaPos` (`self.K2_GetActorLocation`))
    (if (or (> _d 9000.0) (> (`self.Atascos`) 5))
      (`self.K2_DestroyActor`))))

(fn `Pensar`
  (locals (Listo :type Boolean :default false))
  (bind _p (`GameplayStatics.GetPlayerPawn` 0))
  (if (`KismetSystemLibrary.IsValid` _p)
    (bind _yo (`self.K2_GetActorLocation` :!pure false))
    (bind _d (`self.GetDistanceTo` _p :!pure false))
    (bind _recto (`KismetMathLibrary.Normal` (`KismetMathLibrary.Multiply_VectorVector` (- (`Actor.K2_GetActorLocation` _p) _yo) (1 1 0))))
    (if (> (`GameplayStatics.GetTimeSeconds`) (`self.ProximoGemido`))
      (set `self.ProximoGemido` (+ (`GameplayStatics.GetTimeSeconds`) (`KismetMathLibrary.RandomFloatInRange` 4.0 11.0)))
      (`GameplayStatics.PlaySoundAtLocation` (select `int` (`KismetMathLibrary.RandomIntegerInRange` 0 2) :`0` "/Game/LaSerena/Juego/Sonidos/S_LS_Zombi_1.S_LS_Zombi_1" :`1` "/Game/LaSerena/Juego/Sonidos/S_LS_Zombi_2.S_LS_Zombi_2" :`2` "/Game/LaSerena/Juego/Sonidos/S_LS_Zombi_3.S_LS_Zombi_3" :!type "SoundBase Object Reference") _yo (struct) 0.9 (`KismetMathLibrary.RandomFloatInRange` 0.85 1.2) 0.0 "/Game/LaSerena/Juego/Sonidos/SA_LS_Zombi.SA_LS_Zombi"))
    (if (< _d 150.0)
      (set `self.Direccion` (0 0 0))
      (`self.K2_SetActorRotation` (`KismetMathLibrary.MakeRotFromX` _recto) false)
      (if (> (- (`GameplayStatics.GetTimeSeconds`) (`self.UltimoAtaque`)) 1.5)
        (`self.Atacar`))
      (elif (< _d 260.0)
        (set `self.Direccion` _recto)
        (else
          (set `local.Listo` false)
          (for i (range 0 7)
            (if (not (`local.Listo`))
              (bind _dir (`KismetMathLibrary.RotateAngleAxis` _recto (* (`self.Lado`) (select `int` i :`0` 0.0 :`1` 40.0 :`2` -40.0 :`3` 80.0 :`4` -80.0 :`5` 125.0 :`6` -125.0)) (0 0 1)))
              (bind (_h _choca) (`KismetSystemLibrary.SphereTraceSingle` _yo (+ _yo (`KismetMathLibrary.Multiply_VectorFloat` _dir 130.0)) 30.0 "TraceTypeQuery2" false (`|MakeArray`) "None" true))
              (if (not _choca)
                (set `self.Direccion` _dir)
                (set `local.Listo` true)))))))))
