/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 포커 카드: 5티어 투척 무기 (던전에서 자연 생성)
 *  - 아주 빠르게 회전하며 날아감
 *  - 최소 피해는 낮고 최대 피해는 높으며, 피해가 고르게(도박처럼) 나옴
 *  - 8% 확률로 '에이스'가 나와 최대 피해를 줌
 */

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Momentum;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.items.trinkets.ThirteenLeafClover;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.utils.Random;

public class PokerCard extends MissileWeapon {

	//에이스가 나올 확률 (최대 피해)
	public static final float ACE_CHANCE = 0.08f;

	{
		image = ItemSpriteSheet.POKER_CARD;
		hitSound = Assets.Sounds.HIT_SLASH;
		hitSoundPitch = 1.4f;

		tier = 5;
		baseUses = 6;   //얇은 종이 카드라 금방 닳음
	}

	//최소 피해: 4 (+1/강화), 원래 5티어 10보다 훨씬 낮음
	@Override
	public int min( int lvl ){
		return 4 + lvl;
	}

	//최대 피해: 34 (+6/강화), 원래 5티어 25(+5)보다 높음
	@Override
	public int max( int lvl ){
		return 34 + 6 * lvl;
	}

	//던질 때마다 카드 한 장을 뽑는 것처럼, 최소~최대 사이가 고르게 나옴
	private transient boolean lastAce = false;

	@Override
	public int damageRoll( Char owner ){
		lastAce = false;
		if (!(owner instanceof Hero)) return super.damageRoll( owner );
		int lo = min(), hi = max();
		int roll;
		if (Random.Float() < ACE_CHANCE){
			roll = hi;
			lastAce = true;
		} else if (Random.Float() < ThirteenLeafClover.alterHeroDamageChance()){
			roll = ThirteenLeafClover.alterDamageRoll( lo, hi );
		} else {
			roll = Random.IntRange( lo, hi );
		}
		int damage = augment.damageFactor( roll );
		//남는 힘 보너스는 다른 투척 무기와 같음
		int exStr = ((Hero) owner).STR() - STRReq();
		if (exStr > 0) damage += Hero.heroDamageIntRange( 0, exStr );
		if (owner.buff( Momentum.class ) != null && owner.buff( Momentum.class ).freerunning()){
			damage = Math.round( damage * (1f + 0.15f * ((Hero) owner).pointsInTalent( Talent.PROJECTILE_MOMENTUM )) );
		}
		return damage;
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ){
		if (lastAce && defender.sprite != null && defender.sprite.visible){
			defender.sprite.showStatus( CharSprite.NEUTRAL, Messages.get( PokerCard.class, "ace" ) );
		}
		lastAce = false;
		return super.proc( attacker, defender, damage );
	}
}
