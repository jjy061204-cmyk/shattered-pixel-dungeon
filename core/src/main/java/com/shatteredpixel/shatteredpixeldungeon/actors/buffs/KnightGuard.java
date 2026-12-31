/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 완전한 인장의 힘 (12-25): 레벨에 비례한 방어막이 저절로 다시 차오름(옛 전사처럼) + 체력이 0이 되는 순간을 한 번 1로 버팀(1턴, 보스를 처치하면 충전)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.KnightTalents;
import com.shatteredpixel.shatteredpixeldungeon.effects.Flare;
import com.shatteredpixel.shatteredpixeldungeon.items.CompleteSeal;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;

public class KnightGuard extends ShieldBuff {

	{
		type = buffType.POSITIVE;
		revivePersists = true;
		detachesAtZero = false;
		shieldUsePriority = 2;
	}

	private float partial = 0;
	private boolean stand = true;     //체력 1로 버티기 (최대 1회)

	public boolean standReady(){ return stand; }

	//완전한 인장이 붙은 갑옷을 입고 있어야 함
	public static boolean sealed( Hero hero ){
		Armor a = hero.belongings.armor();
		return a != null && a.checkSeal() instanceof CompleteSeal;
	}

	public int maxShield(){
		return target instanceof Hero && sealed( (Hero) target ) ? CompleteSeal.capacity( (Hero) target ) : 0;
	}

	@Override
	public boolean act(){
		int max = maxShield();
		if (shielding() < max){
			if (Regeneration.regenOn()) partial += (target instanceof Hero ? KnightTalents.sealHaste( (Hero) target ) : 1f) / (30f * (float) Math.pow( 0.9f, max - shielding() - 1 ));
			while (partial >= 1){
				partial--;
				incShield();
			}
		} else {
			partial = 0;
			if (shielding() > max) decShield();
		}
		spend( TICK );
		return true;
	}

	//특성으로 바로 채움 (최대치까지만)
	public int refill( int amount ){
		int n = Math.max( 0, Math.min( amount, maxShield() - shielding() ) );
		if (n > 0) incShield( n );
		return n;
	}

	//Char.damage: 체력이 0 이하가 된 순간. 버티면 true (체력은 1로)
	public static boolean hold( Hero hero ){
		if (hero.buff( Standing.class ) != null) return true;
		KnightGuard g = hero.buff( KnightGuard.class );
		if (g == null || !g.stand || !sealed( hero )) return false;
		g.stand = false;
		Buff.affect( hero, Standing.class, Standing.DURATION );
		if (hero.sprite != null){
			hero.sprite.showStatus( CharSprite.POSITIVE, Messages.get( KnightGuard.class, "held" ) );
			new Flare( 6, 26 ).color( 0xFFD860, true ).show( hero.sprite, 1.2f );
		}
		GameScene.flash( 0x40FFE080 );
		Sample.INSTANCE.play( Assets.Sounds.HIT_PARRY, 1f, 0.6f );
		GLog.w( Messages.get( KnightGuard.class, "held_log" ) );
		KnightTalents.onHeld( hero );
		BuffIndicator.refreshHero();
		return true;
	}

	//GameScene.bossSlain
	public static void onBossSlain(){
		KnightGuard g = Dungeon.hero == null ? null : Dungeon.hero.buff( KnightGuard.class );
		if (g == null || g.stand) return;
		g.stand = true;
		GLog.p( Messages.get( KnightGuard.class, "recharged" ) );
		BuffIndicator.refreshHero();
	}

	//버티는 1턴: 체력이 1 아래로 내려가지 않음 (피해는 그대로 받음)
	public static class Standing extends FlavourBuff {
		public static final float DURATION = 1f;
		{ type = buffType.POSITIVE; }
		@Override public int icon(){ return BuffIndicator.SEAL_SHIELD; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 1.5f, 1.2f, 0.4f ); }
	}

	@Override public int icon(){ return maxShield() > 0 ? BuffIndicator.SEAL_SHIELD : BuffIndicator.NONE; }

	//버틸 힘이 남아 있으면 금빛, 다 썼으면 잿빛
	@Override public void tintIcon( Image icon ){
		icon.resetColor();
		if (stand) icon.hardlight( 1.3f, 1.1f, 0.5f );
		else icon.brightness( 0.65f );
	}
	@Override public String iconTextDisplay(){ return Integer.toString( shielding() ); }
	@Override public float iconFadePercent(){ return Math.max( 0, 1f - shielding() / (float) Math.max( 1, maxShield() ) ); }
	@Override public String desc(){
		return Messages.get( this, "desc", shielding(), maxShield() ) + "\n\n" + Messages.get( this, stand ? "stand_ready" : "stand_spent" );
	}

	@Override public void storeInBundle( Bundle b ){ super.storeInBundle( b ); b.put( "partial", partial ); b.put( "stand", stand ); }
	@Override public void restoreFromBundle( Bundle b ){ super.restoreFromBundle( b ); partial = b.getFloat( "partial" ); stand = b.getBoolean( "stand" ); }
}
