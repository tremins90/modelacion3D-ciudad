(animgraph `AnimGraph`
  (bind StateMachine_1 (`StateMachine` :`Machine` `Main States`))
  (bind SequencePlayer_9 (`SequencePlayer` :`Sequence` /Game/Characters/Mannequins/Anims/Pistol/MF_Pistol_Idle_ADS.MF_Pistol_Idle_ADS :`PlayRate` 0.6))
  (bind LayeredBoneBlend_0 (`LayeredBoneBlend` :`BlendWeights` [0.55] :`BasePose` StateMachine_1 :`BlendPoses_0` SequencePlayer_9 :`LayerSetup` [(struct :`BranchFilters` [(struct :`BoneName` clavicle_l) (struct :`BoneName` clavicle_r)])]))
  (bind Slot_0 (`Slot` :`Source` LayeredBoneBlend_0))
  (bind ControlRig_0 (`ControlRig` :`Source` Slot_0 :`ShouldDoIKTrace` (not (`self.IsFalling`)) :`ControlRigAssetReference` (struct :`BlueprintRigClass` /Game/Characters/Mannequins/Rigs/CR_Mannequin_FootIK.CR_Mannequin_FootIK_C) :`AlphaBoolBlend` (struct :`BlendOption` Linear)))
  (bind Root_0 (`Root` :`Result` ControlRig_0))
  (bind StateMachine_0 (`StateMachine` :`Machine` `Locomotion`))
  (bind SaveCachedPose_0 (`SaveCachedPose` :`CacheName` "Locomotion" :`Pose` StateMachine_0)))
