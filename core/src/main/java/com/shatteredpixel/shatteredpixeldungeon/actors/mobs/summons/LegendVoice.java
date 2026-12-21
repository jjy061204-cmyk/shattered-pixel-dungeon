/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 5성 전설 소환수의 상황별 대사 (메마른 장미의 유령처럼): 불려 나올 때·보스를 볼 때·쓰러질 때·레벨이 오를 때·적을 쓰러뜨릴 때·
 * 소환사의 체력이 낮을 때·한가할 때·말을 걸 때(자리를 바꾸거나 전용 창의 '말 걸기')
 * 문구는 actors.mobs.summons.legendvoice.<이름>_<상황>_<번호> (tools/art-src/summoner/msgs_legends.py, 개수는 COUNTS와 맞출 것)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.utils.Random;

import java.util.HashMap;

public class LegendVoice {

	public static final String APPEAR = "appear", BOSS = "boss", FAINT = "faint", LEVELUP = "levelup", KILL = "kill",
			HERO_LOW = "hero_low", IDLE = "idle", INTERACT = "interact";

	private static final HashMap<String, Integer> COUNTS = new HashMap<>();
	static {
		COUNTS.put( APPEAR, 2 ); COUNTS.put( BOSS, 2 ); COUNTS.put( FAINT, 1 ); COUNTS.put( LEVELUP, 1 );
		COUNTS.put( KILL, 2 ); COUNTS.put( HERO_LOW, 1 ); COUNTS.put( IDLE, 3 ); COUNTS.put( INTERACT, 4 );
	}

	//전설의 영문 이름 (문구 키) — SummonMob 안 클래스 이름을 소문자로. 5성이 아니면 null
	public static String key( Mob m ){
		if (!(m instanceof SummonMob) || ((SummonMob) m).tier < 5) return null;
		return m.getClass().getSimpleName().toLowerCase( java.util.Locale.ENGLISH );
	}

	public static boolean isLegend( Mob m ){
		return key( m ) != null;
	}

	public static String title( Mob m ){
		String k = key( m );
		return k == null ? "" : Messages.get( LegendVoice.class, k + "_title" );
	}

	public static String lore( Mob m ){
		String k = key( m );
		return k == null ? "" : Messages.get( LegendVoice.class, k + "_lore" );
	}

	//상황에 맞는 대사 하나 (없으면 null)
	public static String line( Mob m, String situation ){
		String k = key( m );
		Integer n = COUNTS.get( situation );
		if (k == null || n == null) return null;
		return Messages.get( LegendVoice.class, k + "_" + situation + "_" + Random.Int( n ) );
	}

	//말함: 기록창에 "이름: 대사" + 머리 위에 짧게 표시. 영웅이 볼 수 있을 때만
	public static void say( Mob m, String situation ){
		if (m == null || Dungeon.hero == null || Dungeon.level == null) return;
		if (m.pos < 0 || m.pos >= Dungeon.level.length() || !Dungeon.level.heroFOV[m.pos]) return;
		String l = line( m, situation );
		if (l == null) return;
		if (m instanceof SummonMob) ((SummonMob) m).voiceCd = 25;
		GLog.newLine();
		GLog.i( Messages.get( LegendVoice.class, "said", Messages.titleCase( m.name() ), l ) );
		if (m.sprite != null && m.sprite.parent != null){
			m.sprite.emitter().burst( com.shatteredpixel.shatteredpixeldungeon.effects.Speck.factory( com.shatteredpixel.shatteredpixeldungeon.effects.Speck.NOTE ), 1 );
		}
	}

	//확률로만 말함 (같은 상황이 너무 자주 나오지 않게, 다른 대사 뒤 잠깐은 쉼)
	public static void maybe( Mob m, String situation, float chance ){
		if (!isLegend( m )) return;
		if (((SummonMob) m).voiceCd > 0) return;
		if (Random.Float() < chance) say( m, situation );
	}

	//매 턴: 보스를 처음 볼 때·소환사가 위험할 때·한가할 때
	public static void tick( SummonMob m ){
		if (!isLegend( m ) || m.alignment != Char.Alignment.ALLY || Dungeon.hero == null) return;
		if (m.voiceCd > 0) m.voiceCd--;
		if (m.heroLowCd > 0) m.heroLowCd--;
		boolean enemyNear = false;
		for (Mob e : Dungeon.level.mobs){
			if (e.alignment != Char.Alignment.ENEMY || !Dungeon.level.heroFOV[e.pos]) continue;
			enemyNear = true;
			if (Char.hasProp( e, Char.Property.BOSS ) && m.bossSaid != Dungeon.depth){
				m.bossSaid = Dungeon.depth;
				say( m, BOSS );
				return;
			}
		}
		Char h = Dungeon.hero;
		if (h.isAlive() && h.HP < h.HT * 0.3f && m.heroLowCd <= 0){
			m.heroLowCd = 60;
			say( m, HERO_LOW );
			return;
		}
		if (!enemyNear){
			m.idleTurns++;
			if (m.idleTurns > 90 && m.voiceCd <= 0 && Random.Int( 40 ) == 0){
				m.idleTurns = 0;
				say( m, IDLE );
			}
		} else {
			m.idleTurns = 0;
		}
	}
}
