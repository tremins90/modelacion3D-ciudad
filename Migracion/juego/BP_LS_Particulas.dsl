(event `self.ReceiveBeginPlay`
  (`self.SetLifeSpan` 0.7)
  (`PrimitiveComponent.SetMaterial` (`self.Trozos`) 0 (`self.Mat`))
  (for i (range 0 12)
    (bind _v (`KismetMathLibrary.RandomUnitVectorInConeInDegrees` (`self.GetActorForwardVector`) 55.0 :!pure false))
    (`KismetArrayLibrary.Array_Add` (`self.Velocidades`) (`KismetMathLibrary.Multiply_VectorFloat` _v (`KismetMathLibrary.RandomFloatInRange` 80.0 420.0)))
    (bind _e (`KismetMathLibrary.RandomFloatInRange` 0.012 0.045 :!pure false))
    (`InstancedStaticMeshComponent.AddInstance` (`self.Trozos`) (`KismetMathLibrary.MakeTransform` (`self.K2_GetActorLocation`) (`KismetMathLibrary.RandomRotator` true) (`KismetMathLibrary.MakeVector` _e _e _e)) true)))

(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (for i (range 0 (`InstancedStaticMeshComponent.GetInstanceCount` (`self.Trozos`)))
    (bind _v (`KismetArrayLibrary.Array_Get` (`self.Velocidades`) i))
    (bind _t (`InstancedStaticMeshComponent.GetInstanceTransform` (`self.Trozos`) i true))
    (`InstancedStaticMeshComponent.UpdateInstanceTransform` (`self.Trozos`) i (`KismetMathLibrary.MakeTransform` (+ (.location _t) (`KismetMathLibrary.Multiply_VectorFloat` _v DeltaSeconds)) (.rotation _t) (`KismetMathLibrary.Multiply_VectorFloat` (.scale _t) (- 1.0 (* DeltaSeconds 1.6)))) true true true)
    (`KismetArrayLibrary.Array_Set` (`self.Velocidades`) i (+ _v (`KismetMathLibrary.Multiply_VectorFloat` (0 0 -980) DeltaSeconds)) false)))
