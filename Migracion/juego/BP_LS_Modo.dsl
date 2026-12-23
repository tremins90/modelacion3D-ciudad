(event `self.ReceiveBeginPlay`
  (`parent.ReceiveBeginPlay`)
  ; Calidad de juego para una RTX 4060 portátil; al salir se restaura
  (`self.Calidad` true)
  (`|SpawnActorFromClass` "/Game/LaSerena/Juego/BP_LS_Oleadas.BP_LS_Oleadas_C" (`KismetMathLibrary.MakeTransform` (0 0 0) (struct) (1 1 1)) "AlwaysSpawn"))

(event `self.ReceiveEndPlay`
  (params (EndPlayReason))
  (`self.Calidad` false))

(fn `Calidad`
  (params (Juego :type Boolean))
  (`KismetSystemLibrary.ExecuteConsoleCommand` (select `bool` Juego :`false` "r.ScreenPercentage 0" :`true` "r.ScreenPercentage 62") null)
  (`KismetSystemLibrary.ExecuteConsoleCommand` (select `bool` Juego :`false` "r.Lumen.HardwareRayTracing 1" :`true` "r.Lumen.HardwareRayTracing 0") null)
  (`KismetSystemLibrary.ExecuteConsoleCommand` (select `bool` Juego :`false` "sg.GlobalIlluminationQuality 3" :`true` "sg.GlobalIlluminationQuality 2") null)
  (`KismetSystemLibrary.ExecuteConsoleCommand` (select `bool` Juego :`false` "sg.ReflectionQuality 3" :`true` "sg.ReflectionQuality 2") null)
  (`KismetSystemLibrary.ExecuteConsoleCommand` (select `bool` Juego :`false` "sg.ShadowQuality 3" :`true` "sg.ShadowQuality 2") null))
