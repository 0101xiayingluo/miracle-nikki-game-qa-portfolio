using System.Collections;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;

namespace GameQaPortfolio.Tests.PlayMode
{
    public sealed class RepeatedClickGuardTests
    {
        [UnityTest]
        public IEnumerator RapidRepeatedClick_IsDebounced_ThenRecovers()
        {
            var gameObject = new GameObject("reward-button-test");
            var controller = gameObject.AddComponent<RewardClaimButtonController>();

            Assert.That(controller.TryHandleClick(), Is.True);
            Assert.That(controller.TryHandleClick(), Is.False);
            Assert.That(controller.AcceptedClickCount, Is.EqualTo(1));

            yield return new WaitForSecondsRealtime(0.06f);

            Assert.That(controller.TryHandleClick(), Is.True);
            Assert.That(controller.AcceptedClickCount, Is.EqualTo(2));
            Object.Destroy(gameObject);
        }
    }
}
