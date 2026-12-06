using System;
using System.Collections.Generic;
using UnityEngine;

namespace GameQaPortfolio
{
    public enum EconomyStatus
    {
        Success,
        Duplicate,
        InvalidArgument,
        InsufficientResource
    }

    public sealed class EconomyResult
    {
        public EconomyStatus Status { get; }
        public int Stamina { get; }
        public int Coins { get; }

        public EconomyResult(EconomyStatus status, int stamina, int coins)
        {
            Status = status;
            Stamina = stamina;
            Coins = coins;
        }
    }

    /// <summary>
    /// Pure C# domain service used to demonstrate deterministic economy-rule tests.
    /// It is portfolio code and is not extracted from the commercial game.
    /// </summary>
    public sealed class GameEconomyService
    {
        private readonly HashSet<string> _settlementIds = new HashSet<string>();
        private readonly HashSet<string> _rewardIds = new HashSet<string>();
        private readonly HashSet<string> _orderIds = new HashSet<string>();
        private readonly Dictionary<string, int> _inventory = new Dictionary<string, int>();

        public int Stamina { get; private set; }
        public int Coins { get; private set; }

        public GameEconomyService(int stamina, int coins)
        {
            if (stamina < 0 || coins < 0)
            {
                throw new ArgumentOutOfRangeException("Initial resources cannot be negative.");
            }

            Stamina = stamina;
            Coins = coins;
        }

        public int GetItemCount(string itemId)
        {
            return _inventory.TryGetValue(itemId, out int count) ? count : 0;
        }

        public EconomyResult SpendStamina(int amount)
        {
            if (amount <= 0)
            {
                return Snapshot(EconomyStatus.InvalidArgument);
            }

            if (Stamina < amount)
            {
                return Snapshot(EconomyStatus.InsufficientResource);
            }

            Stamina -= amount;
            return Snapshot(EconomyStatus.Success);
        }

        public EconomyResult SettleLevel(string requestId, int staminaCost, int coinReward)
        {
            if (string.IsNullOrWhiteSpace(requestId) || staminaCost <= 0 || coinReward < 0)
            {
                return Snapshot(EconomyStatus.InvalidArgument);
            }

            if (_settlementIds.Contains(requestId))
            {
                return Snapshot(EconomyStatus.Duplicate);
            }

            if (Stamina < staminaCost)
            {
                return Snapshot(EconomyStatus.InsufficientResource);
            }

            _settlementIds.Add(requestId);
            Stamina -= staminaCost;
            Coins += coinReward;
            return Snapshot(EconomyStatus.Success);
        }

        public EconomyStatus ClaimReward(string rewardId, string itemId, int amount)
        {
            if (string.IsNullOrWhiteSpace(rewardId) || string.IsNullOrWhiteSpace(itemId) || amount <= 0)
            {
                return EconomyStatus.InvalidArgument;
            }

            if (!_rewardIds.Add(rewardId))
            {
                return EconomyStatus.Duplicate;
            }

            _inventory[itemId] = GetItemCount(itemId) + amount;
            return EconomyStatus.Success;
        }

        public EconomyStatus CompletePurchase(string orderId, int coinCost, string itemId, int amount)
        {
            if (string.IsNullOrWhiteSpace(orderId) || string.IsNullOrWhiteSpace(itemId) || coinCost <= 0 || amount <= 0)
            {
                return EconomyStatus.InvalidArgument;
            }

            if (_orderIds.Contains(orderId))
            {
                return EconomyStatus.Duplicate;
            }

            if (Coins < coinCost)
            {
                return EconomyStatus.InsufficientResource;
            }

            _orderIds.Add(orderId);
            Coins -= coinCost;
            _inventory[itemId] = GetItemCount(itemId) + amount;
            return EconomyStatus.Success;
        }

        public static bool IsActivityOpen(DateTimeOffset now, DateTimeOffset start, DateTimeOffset end)
        {
            if (end <= start)
            {
                return false;
            }

            return now >= start && now < end;
        }

        private EconomyResult Snapshot(EconomyStatus status)
        {
            return new EconomyResult(status, Stamina, Coins);
        }
    }

    /// <summary>Simple client-side debounce component for a PlayMode test.</summary>
    public sealed class RewardClaimButtonController : MonoBehaviour
    {
        [SerializeField] private float clickCooldownSeconds = 0.05f;
        private float _nextAllowedTime;

        public int AcceptedClickCount { get; private set; }

        public bool TryHandleClick()
        {
            if (Time.unscaledTime < _nextAllowedTime)
            {
                return false;
            }

            _nextAllowedTime = Time.unscaledTime + clickCooldownSeconds;
            AcceptedClickCount++;
            return true;
        }
    }
}
