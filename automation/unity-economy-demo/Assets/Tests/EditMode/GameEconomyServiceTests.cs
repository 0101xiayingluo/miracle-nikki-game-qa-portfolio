using System;
using NUnit.Framework;

namespace GameQaPortfolio.Tests.EditMode
{
    public sealed class GameEconomyServiceTests
    {
        [Test]
        public void SpendStamina_EnoughBalance_DeductsExactlyOnce()
        {
            var service = new GameEconomyService(30, 1000);

            EconomyResult result = service.SpendStamina(6);

            Assert.That(result.Status, Is.EqualTo(EconomyStatus.Success));
            Assert.That(service.Stamina, Is.EqualTo(24));
        }

        [Test]
        public void SpendStamina_InsufficientBalance_DoesNotCreateNegativeAsset()
        {
            var service = new GameEconomyService(5, 1000);

            EconomyResult result = service.SpendStamina(6);

            Assert.That(result.Status, Is.EqualTo(EconomyStatus.InsufficientResource));
            Assert.That(service.Stamina, Is.EqualTo(5));
        }

        [Test]
        public void ClaimReward_SameRewardId_IsIdempotent()
        {
            var service = new GameEconomyService(30, 1000);

            Assert.That(service.ClaimReward("daily-20260501", "diamond", 20), Is.EqualTo(EconomyStatus.Success));
            Assert.That(service.ClaimReward("daily-20260501", "diamond", 20), Is.EqualTo(EconomyStatus.Duplicate));
            Assert.That(service.GetItemCount("diamond"), Is.EqualTo(20));
        }

        [Test]
        public void SettleLevel_SameRequestId_DoesNotDoubleChargeOrDoubleGrant()
        {
            var service = new GameEconomyService(30, 1000);

            Assert.That(service.SettleLevel("settle-001", 6, 120).Status, Is.EqualTo(EconomyStatus.Success));
            Assert.That(service.SettleLevel("settle-001", 6, 120).Status, Is.EqualTo(EconomyStatus.Duplicate));
            Assert.That(service.Stamina, Is.EqualTo(24));
            Assert.That(service.Coins, Is.EqualTo(1120));
        }

        [Test]
        public void ActivityWindow_StartInclusive_EndExclusive()
        {
            var start = new DateTimeOffset(2026, 5, 1, 0, 0, 0, TimeSpan.Zero);
            var end = start.AddDays(7);

            Assert.That(GameEconomyService.IsActivityOpen(start, start, end), Is.True);
            Assert.That(GameEconomyService.IsActivityOpen(end.AddTicks(-1), start, end), Is.True);
            Assert.That(GameEconomyService.IsActivityOpen(end, start, end), Is.False);
        }

        [Test]
        public void CompletePurchase_SameOrderId_DeductsAndGrantsOnce()
        {
            var service = new GameEconomyService(30, 1000);

            Assert.That(service.CompletePurchase("order-001", 300, "dress-001", 1), Is.EqualTo(EconomyStatus.Success));
            Assert.That(service.CompletePurchase("order-001", 300, "dress-001", 1), Is.EqualTo(EconomyStatus.Duplicate));
            Assert.That(service.Coins, Is.EqualTo(700));
            Assert.That(service.GetItemCount("dress-001"), Is.EqualTo(1));
        }
    }
}
