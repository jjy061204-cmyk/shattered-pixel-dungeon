/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 마도사 갑옷 기술 '마력 해방' (12-25): 12턴 동안 마나 소모 절반, 마법 피해 +20%%
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.magus;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Mana;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility;
import com.shatteredpixel.shatteredpixeldungeon.effects.MageFX;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.ActionIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;

public class ManaRelease extends ArmorAbility {

	{
		baseChargeUse = 35f;
	}

	public static final float DURATION = 12f;
	public static final float RESTORE = 0.5f;   //쓰는 순간 되찾는 마나 (최대치에 대한 비율)

	public static boolean active( Hero hero ){
		return hero != null && hero.buff( Released.class ) != null;
	}

	//12-27 사용자 요청으로 낮춤 (소모 -50% → -25%, 피해 +20% → +10%)
	public static final float SAVE = 0.25f, POWER = 0.10f;

	//얇아진 벽: 소모 감소 25% → +4%p씩
	public static float costMult( Hero hero ){
		return active( hero ) ? 1f - SAVE - 0.04f * hero.pointsInTalent( Talent.THIN_WALLS ) : 1f;
	}

	//쏟아지는 힘: 피해 +10% → +3%p씩
	public static float damageBonus( Hero hero ){
		return active( hero ) ? POWER + 0.03f * hero.pointsInTalent( Talent.OUTPOURING ) : 0f;
	}

	//이어지는 물결: 마법으로 적을 처치하면 지속 +1/2/3/4턴
	public static void onKill( Hero hero ){
		int p = hero.pointsInTalent( Talent.ENDLESS_TIDE );
		Released r = hero.buff( Released.class );
		if (r != null && p > 0) Buff.prolong( hero, Released.class, r.cooldown() + p );
	}

	@Override
	protected void activate( ClassArmor armor, Hero hero, Integer target ){
		armor.charge -= chargeUse( hero );
		armor.updateQuickslot();
		Invisibility.dispel();
		Buff.prolong( hero, Released.class, DURATION );
		Mana m = Mana.of( hero );
		if (m != null){
			int before = m.current();
			m.gain( m.max() * RESTORE );
			if (m.current() > before) hero.sprite.showStatus( MageFX.ARCANE, Messages.get( com.shatteredpixel.shatteredpixeldungeon.actors.hero.MagusTalents.class, "mana", m.current() - before ) );
		}
		hero.sprite.operate( hero.pos );
		MageFX.circle( hero.sprite, null );
		MageFX.play( com.shatteredpixel.shatteredpixeldungeon.effects.FxSheet.A_BLINK, hero.sprite.center() );
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP );
		ActionIndicator.refresh();
		hero.spendAndNext( Actor.TICK );
	}

	@Override
	public String desc(){
		return Messages.get( this, "desc", (int) (100 * RESTORE), (int) DURATION, Math.round( 100 * SAVE ), Math.round( 100 * POWER ) ) + "\n\n" + Messages.get( ArmorAbility.class, "cost", (int) baseChargeUse );
	}

	@Override
	public int icon(){ return HeroIcon.MANA_RELEASE; }

	@Override
	public Talent[] talents(){
		return new Talent[]{ Talent.OUTPOURING, Talent.THIN_WALLS, Talent.ENDLESS_TIDE, Talent.HEROIC_ENERGY };
	}

	public static class Released extends FlavourBuff {
		{ type = buffType.POSITIVE; announced = true; }

		@Override public int icon(){ return BuffIndicator.UPGRADE; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 0.35f, 0.75f, 1.4f ); }
		@Override public float iconFadePercent(){ return Math.max( 0, (DURATION - visualcooldown()) / DURATION ); }
		@Override public String desc(){
			Hero h = (Hero) target;
			return Messages.get( this, "desc", Math.round( 100 * (1f - costMult( h )) ), Math.round( 100 * damageBonus( h ) ), dispTurns() );
		}
		@Override public void detach(){ super.detach(); ActionIndicator.refresh(); }
		@Override public void fx( boolean on ){
			if (on) target.sprite.add( CharSprite.State.ILLUMINATED );
			else target.sprite.remove( CharSprite.State.ILLUMINATED );
		}
	}
}
