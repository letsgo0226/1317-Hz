import Std
namespace GOnline
inductive Mode where
  | onlineReady | onlineUnavailable | offlineUserSelected
  deriving DecidableEq, Repr

-- probe is an externally observed Boolean, not a theorem about physical HTTPS.
def status (online probe : Bool) : Mode :=
  if !online then .offlineUserSelected else
  if probe then .onlineReady else .onlineUnavailable

theorem ready_iff_observed_probe (online probe : Bool) :
    status online probe = .onlineReady ↔ online = true ∧ probe = true := by
  cases online <;> cases probe <;> decide

theorem offline_blocks_ready (probe : Bool) :
    status false probe = .offlineUserSelected := by
  rfl

def outbound (online automatic publicTopic confirmed : Bool) : Bool :=
  online && ((automatic && publicTopic) || confirmed)

theorem private_requires_confirmation (online automatic confirmed : Bool)
    (h : outbound online automatic false confirmed = true) : confirmed = true := by
  cases online <;> cases automatic <;> cases confirmed <;> simp_all [outbound]

-- Atomic transition model. Filesystem semantics and recognition are tested separately.
def activate (previous candidate : Nat) (verified recognized postcheck : Bool) : Nat :=
  if verified && recognized && postcheck then candidate else previous

theorem failed_migration_preserves (previous candidate : Nat) (v r p : Bool)
    (h : v = false ∨ r = false ∨ p = false) :
    activate previous candidate v r p = previous := by
  rcases h with h|h|h <;> simp [activate,h]

#print axioms ready_iff_observed_probe
#print axioms offline_blocks_ready
#print axioms private_requires_confirmation
#print axioms failed_migration_preserves
end GOnline
