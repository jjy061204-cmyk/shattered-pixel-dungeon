/*
 * Shattered Pixel Dungeon 모드: 어나더 마스터의 특성
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero;

import com.shatteredpixel.shatteredpixeldungeon.AnotherMode;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.LuckyChips;
import com.shatteredpixel.shatteredpixeldungeon.actors.elemental.ElementalDamage;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

import java.util.ArrayList;

//어나더 마스터의 기본 특성 (도박사 특성 대신)
// T1 황금 만찬 · 하우스의 눈 · 금 간 아르카나 · 냉정한 응수
// T2 이계의 공명 · 칩 이자 · 다시 섞기 · 승자의 여유 · 돌파의 비결
// T3 운명 거부 · 하우스 마스터
public class MasterTalents {

	private static int pts( Hero h, Talent t ){
		return h == null ? 0 : h.pointsInTalent( t );
	}

	private static LuckyChips chips( Hero h ){
		return h == null ? null : h.buff( LuckyChips.class );
	}

	// ── T1 ──

	//황금 만찬: 먹으면 칩 +1/+2
	public static void onFoodEaten( Hero hero ){
		int p = pts( hero, Talent.GILDED_FEAST );
		LuckyChips lc = chips( hero );
		if (p <= 0 || lc == null) return;
		lc.gain( p );
		if (hero.sprite != null) hero.sprite.showStatus( LuckyChips.CHIP_COLOR, Messages.get( MasterTalents.class, "chips", p ) );
	}

	//하우스의 눈: 3성이 나오면 12/25% 확률로 칩 1개를 돌려받음
	//승자의 여유: 4성 이상이 나오면 최대 체력 5/10% 회복
	public static void onPulled( Hero hero, ArrayList<Gacha.Result> results ){
		LuckyChips lc = chips( hero );
		int eye = pts( hero, Talent.HOUSE_EYE );
		int grace = pts( hero, Talent.WINNERS_GRACE );
		int refund = 0, heal = 0;
		for (Gacha.Result r : results){
			if (r.stars == 3 && eye > 0 && Random.Float() < 0.125f * eye) refund++;
			if (r.stars >= 4 && grace > 0) heal += Math.round( hero.HT * 0.05f * grace );
		}
		if (refund > 0 && lc != null){
			lc.gain( refund );
			GLog.i( Messages.get( MasterTalents.class, "refund", refund ) );
		}
		heal = Math.min( heal, hero.HT - hero.HP );
		if (heal > 0){
			hero.HP += heal;
			if (hero.sprite != null) hero.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( heal ), FloatingText.HEALING );
		}
	}

	//금 간 아르카나: 망가진 카드덱 효과 50% → 65% / 80%
	public static float deckEffectMult( Hero hero ){
		return 1f + 0.3f * pts( hero, Talent.CRACKED_ARCANA );
	}

	//냉정한 응수: 피해를 받으면 다음 공격에 황금 피해 (2/4 + 층/5)
	public static void onHeroDamaged( Hero hero ){
		if (pts( hero, Talent.COLD_COUNTER ) > 0) Buff.affect( hero, Counter.class );
	}

	public static void onAttack( Hero hero, Char enemy ){
		Counter c = hero.buff( Counter.class );
		if (c == null || enemy == null || !enemy.isAlive()) return;
		c.detach();
		int dmg = 2 * pts( hero, Talent.COLD_COUNTER ) + Dungeon.depth / 5;
		ElementalDamage.hit( enemy, dmg, new ElementalDamage.Gold() );
		if (enemy.sprite != null) enemy.sprite.emitter().burst( Speck.factory( Speck.COIN ), 3 );
	}

	public static class Counter extends Buff {
		{
			type = buffType.POSITIVE;
		}

		@Override
		public int icon() {
			return BuffIndicator.UPGRADE;
		}

		@Override
		public void tintIcon( Image icon ) {
			icon.hardlight( 0xFFD45A );
		}
	}

	// ── T2 ──

	//이계의 공명: 마스터의 장비가 확률로 터지는 효과 +10/20%
	public static float resonance( Hero hero ){
		return 1f + 0.1f * pts( hero, Talent.OTHERWORLD_RESONANCE );
	}

	//칩 이자: 새 층에 처음 내려가면 가진 칩의 5/10% (적어도 1/2개)
	public static void onNewFloor( Hero hero ){
		int p = pts( hero, Talent.CHIP_INTEREST );
		LuckyChips lc = chips( hero );
		if (p <= 0 || lc == null) return;
		int n = Math.max( p, Math.round( lc.chips * 0.05f * p ) );
		lc.gain( n );
		GLog.p( Messages.get( MasterTalents.class, "interest", n ) );
	}

	//다시 섞기: 망가진 카드덱 충전 +1/+2
	public static int extraDeckCharges( Hero hero ){
		return pts( hero, Talent.RESHUFFLE );
	}

	//돌파의 비결: 돌파 단계마다 피해·방어 +2/4% 더
	public static float breakBonus( Hero hero ){
		return 0.02f * pts( hero, Talent.BREAKTHROUGH_ART );
	}

	// ── T3 ──

	//운명 거부 (12-20 밤 개편): 체력이 절반 아래로 내려갈수록 회피 +20/40/60%·받는 피해 -5/10/15%까지 (체력 0에 가까울 때 최대)
	//얼마나 깊이 들어왔는지: 체력 50% 이상 0, 체력 0에 가까우면 1
	private static float defyDepth( Hero hero ){
		if (hero == null || pts( hero, Talent.DEFY_FATE ) <= 0 || hero.HT <= 0) return 0;
		float f = (0.5f - hero.HP / (float) hero.HT) / 0.5f;
		return Math.max( 0f, Math.min( 1f, f ) );
	}

	public static float defyEvasion( Hero hero ){
		return 1f + 0.2f * pts( hero, Talent.DEFY_FATE ) * defyDepth( hero );
	}

	public static int defyDamage( Hero hero, int dmg ){
		if (dmg <= 0) return dmg;
		float f = 1f - 0.05f * pts( hero, Talent.DEFY_FATE ) * defyDepth( hero );
		return f >= 1f ? dmg : Math.max( 1, Math.round( dmg * f ) );
	}

	//예전 운명 거부(층마다 한 번 체력 1로 버팀) — 더는 쓰지 않음, 예전 저장의 DefyUsed 버프 때문에 남겨 둠
	public static boolean defyFate( Hero hero ){
		int p = pts( hero, Talent.DEFY_FATE );
		if (p <= 0) return false;
		DefyUsed u = hero.buff( DefyUsed.class );
		if (u != null && u.depth == Dungeon.depth) return false;
		if (u == null) u = Buff.affect( hero, DefyUsed.class );
		u.depth = Dungeon.depth;
		hero.HP = 1;
		Buff.affect( hero, Barrier.class ).setShield( Math.round( hero.HT * 0.1f * p ) );
		if (hero.sprite != null){
			hero.sprite.showStatus( 0xFFD45A, Messages.get( MasterTalents.class, "defy" ) );
			hero.sprite.emitter().burst( Speck.factory( Speck.COIN ), 12 );
		}
		Sample.INSTANCE.play( Assets.Sounds.CHARMS, 1f, 0.8f );
		GLog.p( Messages.get( MasterTalents.class, "defy_log" ) );
		return true;
	}

	public static class DefyUsed extends Buff {
		{
			revivePersists = true;
		}

		public int depth = -1;

		@Override
		public void storeInBundle( Bundle bundle ) {
			super.storeInBundle( bundle );
			bundle.put( "depth", depth );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			depth = bundle.getInt( "depth" );
		}
	}

	//하우스 마스터: 6성 확률 +0.05%p씩, 5성 천장 -10회씩
	public static float sixBonus( Hero hero ){
		return 0.0005f * pts( hero, Talent.HOUSE_MASTER );
	}

	public static int pityBonus( Hero hero ){
		return 10 * pts( hero, Talent.HOUSE_MASTER );
	}

	public static boolean active( Hero hero ){
		return AnotherMode.isMaster( hero );
	}
}
