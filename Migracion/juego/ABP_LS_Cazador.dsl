(animgraph `AnimGraph`
  (bind StateMachine_58 (`StateMachine` :`Machine` `LocomotioStateMachine`))
  (bind SequencePlayer_0 (`SequencePlayer` :`Sequence` /Game/Characters/Mannequins/Anims/Rifle/MF_Rifle_Idle_ADS.MF_Rifle_Idle_ADS))
  (bind RotationOffsetBlendSpace_0 (`RotationOffsetBlendSpace` :`Y` (`self.PitchN`) :`BasePose` SequencePlayer_0 :`AlphaBoolBlend` (struct :`BlendOption` Linear) :`BlendSpace` /Game/Characters/Mannequins/Anims/Rifle/AIM/AO_Rifle.AO_Rifle))
  (bind Slot_0 (`Slot` :`Source` RotationOffsetBlendSpace_0))
  (bind LayeredBoneBlend_1 (`LayeredBoneBlend` :`BasePose` StateMachine_58 :`BlendPoses_0` Slot_0 :`LayerSetup` [(struct :`BranchFilters` [(struct :`BoneName` Spine_01)])]))
  (bind Root_0 (`Root` :`Result` LayeredBoneBlend_1)))
