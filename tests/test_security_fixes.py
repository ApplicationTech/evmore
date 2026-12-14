"""
Security fixes validation tests for EVMORE contracts
Tests all the critical security vulnerabilities that were fixed
"""

import pytest
from ape import accounts, project, chain
from eth_utils import to_wei
from scripts.generate_mining_solution import generate_mining_solution


@pytest.fixture(scope="session", autouse=True)
def setup():
    chain.provider.connect()
    accounts.init_test_account(
        index=0,
        private_key="0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80",
        address="0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266"
    )
    accounts.init_test_account(
        index=1,
        private_key="0x59c6995e998f97a5a0044966f0945389dc9e86dae88c7a8412f4603b6b78690d",
        address="0x70997970C51812dc3A010C7d01b50e0d17dc79C8"
    )
    yield


@pytest.fixture(scope="session")
def owner():
    return accounts.test_accounts[0]


@pytest.fixture(scope="session")
def miner1():
    return accounts.test_accounts[1]


@pytest.fixture
def verifier(owner):
    return owner.deploy(project.KeccakCollisionVerifier)


@pytest.fixture
def token(owner, verifier):
    return owner.deploy(project.EvmoreToken, verifier.address)


def close_genesis_epoch(token, account):
    """
    lastMiningTimestamp starts at 0, so the first proof after deployment
    closes epoch 0 immediately (https://github.com/cryptuon/evmore/issues/5).
    Submit that first proof so later submissions in a test stay in one epoch
    with a single challenge.
    """
    solution = generate_mining_solution(token.currentChallenge(), token.currentDifficulty())
    token.submitProof(solution, sender=account)
    assert token.current_epoch() == 1


def advance_and_close_epoch(token, account):
    """Move time past TARGET_BLOCK_TIME and submit a proof to close the epoch."""
    chain.mine(timestamp=chain.pending_timestamp + token.TARGET_BLOCK_TIME())
    solution = generate_mining_solution(token.currentChallenge(), token.currentDifficulty())
    epoch_before = token.current_epoch()
    token.submitProof(solution, sender=account)
    assert token.current_epoch() == epoch_before + 1


def test_solution_replay_prevention(token, verifier, miner1):
    """
    A solution can only be submitted once. (A solution is tied to the
    challenge, so after an epoch transition an old solution fails
    verification first; replay only matters within one challenge.)
    """
    close_genesis_epoch(token, miner1)

    solution = generate_mining_solution(token.currentChallenge(), token.currentDifficulty())
    assert token.submitProof(solution, sender=miner1)

    # Same challenge, same solution: rejected by the uniqueness check
    with pytest.raises(Exception, match="Solution already used"):
        token.submitProof(solution, sender=miner1)


def test_fair_remainder_distribution(token, verifier, owner):
    """
    Test that remainder distribution works fairly when total reward
    doesn't divide evenly among miners
    """
    # Create scenario with 3 miners and 100 wei reward (100/3 = 33 remainder 1)
    # First miner should get 34 wei, others get 33 wei each

    miners = accounts.test_accounts[:3]
    close_genesis_epoch(token, owner)

    # Add 3 miners to the same epoch (same challenge)
    challenge = token.currentChallenge()
    difficulty = token.currentDifficulty()
    for miner in miners:
        solution = generate_mining_solution(challenge, difficulty)
        token.submitProof(solution, sender=miner)

    # Close the epoch (the closing proof comes from a miner already counted)
    advance_and_close_epoch(token, miners[0])

    current_epoch = token.current_epoch() - 1  # Previous epoch

    # Check reward distribution
    rewards = []
    for miner in miners:
        initial_balance = token.balanceOf(miner)
        token.claimReward(current_epoch, sender=miner)
        final_balance = token.balanceOf(miner)
        reward = final_balance - initial_balance
        rewards.append(reward)

    # With 50 ETH reward and 3 miners:
    # 50 ETH / 3 = 16.666... ETH
    # First miner gets 16.666... + remainder, others get 16.666...
    expected_base = token.INITIAL_REWARD() // 3
    expected_remainder = token.INITIAL_REWARD() % 3

    assert rewards[0] == expected_base + (1 if expected_remainder > 0 else 0)
    assert rewards[1] == expected_base + (1 if expected_remainder > 1 else 0)
    assert rewards[2] == expected_base

    # Verify total is correct
    assert sum(rewards) == token.INITIAL_REWARD()


def test_batch_submission_optimization(token, verifier, miner1):
    """
    Test that batch submission prevents duplicate solutions and processes efficiently
    """
    close_genesis_epoch(token, miner1)
    challenge = token.currentChallenge()
    difficulty = token.currentDifficulty()

    # Generate multiple unique solutions
    solutions = []
    for _ in range(5):
        solution = generate_mining_solution(challenge, difficulty)
        solutions.append(solution)

    # Test successful batch submission
    assert token.submitProofBatch(solutions, sender=miner1)

    # Resubmitting an already-used solution fails the global check
    with pytest.raises(Exception, match="Solution already used"):
        token.submitProofBatch([solutions[0]], sender=miner1)

    # A fresh solution repeated inside one batch fails the in-batch check
    fresh = generate_mining_solution(challenge, difficulty)
    with pytest.raises(Exception, match="Duplicate in batch"):
        token.submitProofBatch([fresh, fresh], sender=miner1)


def test_two_step_ownership_transfer(token, owner, miner1):
    """
    Test the secure two-step ownership transfer pattern
    """
    # Start ownership transfer
    assert token.transferOwnership(miner1.address, sender=owner)
    assert token.pending_owner() == miner1.address
    assert token.owner() == owner.address  # Owner unchanged until accepted

    # Only pending owner can accept
    with pytest.raises(Exception, match="Only pending owner can accept"):
        token.acceptOwnership(sender=owner)

    # Accept ownership
    assert token.acceptOwnership(sender=miner1)
    assert token.owner() == miner1.address
    assert token.pending_owner() == "0x0000000000000000000000000000000000000000"


def test_enhanced_challenge_generation(token, owner):
    """
    A new challenge is generated on every epoch transition, and only then.
    (Pausing does not rotate the challenge.)
    """
    initial_challenge = token.currentChallenge()

    token.pause(sender=owner)
    token.unpause(sender=owner)
    assert token.currentChallenge() == initial_challenge

    close_genesis_epoch(token, owner)
    first_epoch_challenge = token.currentChallenge()
    assert first_epoch_challenge != initial_challenge

    advance_and_close_epoch(token, owner)
    assert token.currentChallenge() != first_epoch_challenge


def test_comprehensive_event_logging(token, verifier, miner1, owner):
    """
    Test that all security-relevant events are properly emitted
    """
    challenge = token.currentChallenge()
    difficulty = token.currentDifficulty()
    solution = generate_mining_solution(challenge, difficulty)

    # Test ProofSubmitted event
    tx_receipt = token.submitProof(solution, sender=miner1)
    proof_events = tx_receipt.decode_logs(token.ProofSubmitted)
    assert len(proof_events) == 1
    assert proof_events[0].miner == miner1.address

    # Force epoch transition and test EpochTransition event
    tx_receipt = chain.mine(timestamp=chain.pending_timestamp + token.TARGET_BLOCK_TIME())

    # Test RewardClaimed event
    current_epoch = token.current_epoch() - 1
    tx_receipt = token.claimReward(current_epoch, sender=miner1)
    reward_events = tx_receipt.decode_logs(token.RewardClaimed)
    assert len(reward_events) == 1
    assert reward_events[0].miner == miner1.address
    assert reward_events[0].amount == token.INITIAL_REWARD()


def test_reentrancy_protection(token, owner, miner1):
    """
    The token has no payable entry point, so it cannot hold ETH and
    withdraw() only ever sends 0 (dead code, see
    https://github.com/cryptuon/evmore/issues/10). Check the behaviour that
    does exist: ETH is rejected, withdraw is owner-only, and the reentrancy
    lock is released afterwards.
    """
    with pytest.raises(Exception):
        owner.transfer(token.address, to_wei(1, "ether"))

    with pytest.raises(Exception, match="Only owner can withdraw"):
        token.withdraw(sender=miner1)

    assert token.withdraw(sender=owner)
    # A second call succeeds only if the lock was cleared
    assert token.withdraw(sender=owner)


def test_gas_dos_prevention(token, verifier, miner1):
    """
    Test that the optimized batch submission prevents gas DoS attacks
    """
    close_genesis_epoch(token, miner1)
    challenge = token.currentChallenge()
    difficulty = token.currentDifficulty()

    # Generate maximum batch size (10 solutions)
    solutions = []
    for _ in range(10):
        solution = generate_mining_solution(challenge, difficulty)
        solutions.append(solution)

    # This should succeed without running out of gas
    gas_before = chain.provider.get_balance(miner1.address)
    tx_receipt = token.submitProofBatch(solutions, sender=miner1)

    # Verify reasonable gas consumption (should be much less than block limit)
    gas_used = tx_receipt.gas_used
    assert gas_used < 5_000_000  # Reasonable upper bound

    # Exceeding the batch size fails. DynArray[..., 10] bounds are enforced
    # by ABI decoding, so this reverts before the "Batch size exceeds limit"
    # assert is reached and there is no reason string to match.
    oversized_batch = [generate_mining_solution(challenge, difficulty) for _ in range(11)]
    with pytest.raises(Exception):
        token.submitProofBatch(oversized_batch, sender=miner1)


def test_ownership_transfer_safety(token, owner):
    """
    Test various edge cases in ownership transfer
    """
    # Cannot transfer to zero address
    with pytest.raises(Exception, match="New owner cannot be zero address"):
        token.transferOwnership("0x0000000000000000000000000000000000000000", sender=owner)

    # Cannot transfer to self
    with pytest.raises(Exception, match="New owner cannot be current owner"):
        token.transferOwnership(owner.address, sender=owner)

    # Test renounce ownership
    assert token.renounceOwnership(sender=owner)
    assert token.owner() == "0x0000000000000000000000000000000000000000"


def test_solution_hash_tracking(token, verifier, miner1, owner):
    """
    Solution hashes are tracked globally: another account cannot resubmit a
    used solution in the same epoch, and after the challenge rotates the old
    solution no longer verifies at all.
    """
    close_genesis_epoch(token, owner)

    solution = generate_mining_solution(token.currentChallenge(), token.currentDifficulty())
    token.submitProof(solution, sender=miner1)

    # Another account copying the solution in the same epoch is rejected
    with pytest.raises(Exception, match="Solution already used"):
        token.submitProof(solution, sender=owner)

    # After several epoch transitions the old solution is still unusable
    for _ in range(3):
        advance_and_close_epoch(token, owner)
    with pytest.raises(Exception):
        token.submitProof(solution, sender=miner1)
