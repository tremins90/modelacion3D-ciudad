; Peatón: camina por la lista de puntos Ruta (cm) y se detiene si hay alguien o algo adelante
(event `self.ReceiveBeginPlay`
  (set `self.Rapidez` (`self.Crucero`)))

(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (`self.Avanzar` DeltaSeconds))

(fn `Avanzar`
  (params (Delta :type "Float (double-precision)"))
  (bind _pos (`self.K2_GetActorLocation`))
  (bind _ade (`self.GetActorForwardVector`))
  (bind _ini (+ _pos (`KismetMathLibrary.Multiply_VectorFloat` _ade 45.0) (`KismetMathLibrary.MakeVector` 0.0 0.0 95.0)))
  (bind (_hit _ok) (`KismetSystemLibrary.SphereTraceSingleForObjects` _ini (+ _ini (`KismetMathLibrary.Multiply_VectorFloat` _ade 110.0)) 22.0 (`|MakeArray` "ObjectTypeQuery2" "ObjectTypeQuery3" "ObjectTypeQuery5" :!type "EObjectTypeQuery Enum") false (`|MakeArray`) "None" true))
  (bind (_bl _io _ti _di _lo _ip _no _in _pm _actor) (`GameplayStatics.BreakHitResult` _hit))
  (bind _meta (select `bool` _ok :`false` (`self.Crucero`) :`true` (`KismetMathLibrary.FClamp` (* 3.0 (- _di 35.0)) 0.0 (`self.Crucero`))))
  (set `self.Rapidez` (`KismetMathLibrary.FInterpTo_Constant` (`self.Rapidez`) _meta Delta (select `bool` (> _meta (`self.Rapidez`)) :`false` 500.0 :`true` 150.0)))
  (`SkeletalMeshComponent.SetPlayRate` (`self.Figura`) (/ (`self.Rapidez`) 150.0))
  (bind _obj (`KismetArrayLibrary.Array_Get` (`self.Ruta`) (`self.Indice`)))
  (bind _falta (`KismetMathLibrary.Vector_Distance2D` _obj _pos))
  (if (< _falta (+ 12.0 (* (`self.Rapidez`) Delta)))
    (set `self.Indice` (+ (`self.Indice`) 1))
    (if (>= (`self.Indice`) (`KismetArrayLibrary.Array_Length` (`self.Ruta`)))
      ; El último punto es igual al primero: el circuito es continuo
      (set `self.Indice` 1)
      (`self.K2_SetActorLocation` (`KismetArrayLibrary.Array_Get` (`self.Ruta`) 0) false true)))
  (bind _dir (`KismetMathLibrary.FindLookAtRotation` (`self.K2_GetActorLocation`) (`KismetArrayLibrary.Array_Get` (`self.Ruta`) (`self.Indice`))))
  (`self.K2_SetActorLocationAndRotation` (`KismetMathLibrary.VInterpTo_Constant` (`self.K2_GetActorLocation`) (`KismetArrayLibrary.Array_Get` (`self.Ruta`) (`self.Indice`)) Delta (`self.Rapidez`)) (`KismetMathLibrary.RInterpTo` (`self.K2_GetActorRotation`) _dir Delta 4.5) false false))
