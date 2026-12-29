/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 유물수집가 갑옷 능력 '유물 개방': 한동안 지닌 유물의 효과가 50% 강해짐 (12-30, 사용자 요청)
 *  유물 본래의 효과는 CollectorBonus.surge(), 고유 능력은 CollectorBonus.grace()를 물어봄
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.collector;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.watabou.noosa.audio.Sample;

public class RelicUnleash extends ArmorAbility {

	{
		baseChargeUse = 35f;
	}

	public static final float DURATION = 15f, POWER = 0.5f;

	public static boolean open( Hero hero ){
		return hero != null && hero.buff( Opened.class ) != null;
	}

	//긴 여운: 지속 +3/6/9/12턴
	private static float duration( Hero hero ){
		return DURATION + 3f * hero.pointsInTalent( Talent.LINGERING_RELIC );
	}

	@Override
	protected void activate( ClassArmor armor, Hero hero, Integer target ){
		armor.charge -= chargeUse( hero );
		armor.updateQuickslot();
		Invisibility.dispel();
		Buff.prolong( hero, Opened.class, duration( hero ) );
		//차오르는 유물: 쓰는 순간 장착한 유물이 충전됨
		int p = hero.pointsInTalent( Talent.BRIMMING_RELIC );
		if (p > 0) for (Buff b : hero.buffs()){
			if (b instanceof Artifact.ArtifactBuff && !((Artifact.ArtifactBuff) b).isCursed()) ((Artifact.ArtifactBuff) b).charge( hero, 2f * p );
		}
		hero.sprite.operate( hero.pos );
		hero.sprite.centerEmitter().burst( MagicMissile.WhiteParticle.YELLOW, 16 );
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP );
		Sample.INSTANCE.play( Assets.Sounds.EVOKE, 0.8f, 0.9f );
		Item.updateQuickslot();
		hero.spendAndNext( Actor.TICK );
	}

	//유물의 비호: 개방하는 동안 유물을 쓸 때마다 보호막 (CollectorBonus.onUse)
	public static void onUse( Hero hero ){
		int p = hero.pointsInTalent( Talent.RELIC_SHELTER );
		if (p <= 0 || !open( hero )) return;
		Buff.affect( hero, Barrier.class ).setShield( 5 * p );
		if (hero.sprite != null) hero.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( 5 * p ), FloatingText.SHIELDING );
	}

	@Override
	public String desc(){
		return Messages.get( this, "desc", (int) DURATION, Math.round( 100 * POWER ) ) + "\n\n" + Messages.get( ArmorAbility.class, "cost", (int) baseChargeUse );
	}

	@Override
	public int icon(){ return HeroIcon.RELIC_UNLEASH; }

	@Override
	public Talent[] talents(){
		return new Talent[]{ Talent.LINGERING_RELIC, Talent.BRIMMING_RELIC, Talent.RELIC_SHELTER, Talent.HEROIC_ENERGY };
	}

	public static class Opened extends FlavourBuff {
		{ type = buffType.POSITIVE; announced = true; }

		@Override public int icon(){ return BuffIndicator.RELIC_UNLEASH; }
		@Override public float iconFadePercent(){ return Math.max( 0, (DURATION - visualcooldown()) / DURATION ); }
		@Override public String desc(){ return Messages.get( this, "desc", Math.round( 100 * POWER ), dispTurns() ); }
		@Override public void detach(){ super.detach(); Item.updateQuickslot(); }
		@Override public void fx( boolean on ){
			if (on) target.sprite.add( CharSprite.State.ILLUMINATED );
			else target.sprite.remove( CharSprite.State.ILLUMINATED );
		}
	}
}
