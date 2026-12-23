/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 어나더 테이머 '소환사'의 소환 (소환 주문서로 부르는 1~5성 소환수, 같은 별끼리 합쳐 승급)
 *
 *  - 소환수는 테이머의 동료와 똑같이 캡슐에 담기고 꺼내 싸움 (TamerPartner.Bond에 별(stars) 1~5)
 *  - 종은 별마다 정해진 소환사 전용 몬스터 가운데 하나 (actors/mobs/summons/SummonMob.TIERS — 1성 슬라임·고블린·요정…,
 *    5성은 이름을 가진 전설), 레벨은 층 깊이 ±1 (잡은 동료와 같음). 승급해도 종은 그대로
 *  - 별에 따라 능력치: 체력 ×1 / 1.25 / 1.6 / 2.05 / 2.6, 공격력 ×1 / 1.2 / 1.45 / 1.75 / 2.1,
 *    명중·회피 +2·별(1성 위), 방어 +1·별 (TamerPartner.Bond)
 *  - 별 확률: 1성 46 · 2성 30 · 3성 16 · 4성 6.5 · 5성 1.5% — 계약 반지 강화마다 1성 몫이 2·3·4·5성으로 옮겨 감
 *  - 승급: 1·2성은 연금술 에너지(8 / 16)만으로 올리거나, 같은 별 소환수 2마리를 합침.
 *          3성부터는 같은 별 소환수 3마리를 합쳐야 함 (고른 한 마리가 남고 나머지는 재료로 사라짐)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.summoner;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.MobSpawner;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Rat;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;
import com.watabou.utils.Reflection;

import java.util.ArrayList;
import java.util.List;

public class Summoning {

	public static final int MAX_STARS = 5;

	//별 확률 (1~5성, 합 100)
	private static final float[] BASE_ODDS = { 46f, 30f, 16f, 6.5f, 1.5f };
	//계약 반지 강화 한 번마다 1성 몫에서 옮겨 가는 양 (2·3·4·5성)
	private static final float[] RING_SHIFT = { 0f, 2f, 1.5f, 0.8f, 0.3f };

	public static float[] odds( int ringLevel ){
		float[] o = BASE_ODDS.clone();
		for (int s = 1; s < 5; s++){
			float d = RING_SHIFT[s] * ringLevel;
			o[s] += d;
			o[0] -= d;
		}
		//특성 '별의 배열': 4성 +1%p·5성 +0.5%p (점수마다), 1성 몫에서 옮김
		int sa = Dungeon.hero == null ? 0 : Dungeon.hero.pointsInTalent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.STAR_ALIGNMENT );
		if (sa > 0){
			o[3] += 1f * sa; o[4] += 0.5f * sa; o[0] -= 1.5f * sa;
		}
		return o;
	}

	public static int rollStars( int ringLevel ){
		float[] o = odds( ringLevel );
		float r = Random.Float( 100f );
		for (int s = 0; s < 5; s++){
			if (r < o[s]) return s + 1;
			r -= o[s];
		}
		return 1;
	}

	public static int stars( Mob m ){
		TamerPartner.Bond b = m == null ? null : m.buff( TamerPartner.Bond.class );
		return b == null ? 0 : b.stars;
	}

	//지금 층에 나오는 몬스터 가운데 동료가 될 수 있는 것 하나
	public static Class<? extends Mob> pickSpecies(){
		int d = Math.max( 1, Math.min( 25, Dungeon.depth ) );
		ArrayList<Class<? extends Mob>> rot = new ArrayList<>();
		try { rot.addAll( MobSpawner.getMobRotation( d ) ); } catch (Exception ignored){}
		Random.shuffle( rot );
		for (Class<? extends Mob> c : rot){
			Mob t = Reflection.newInstance( c );
			if (t != null && TamerPartner.tamable( t )) return c;
		}
		return Rat.class;
	}

	//소환 주문서를 읽음: 새 소환수가 캡슐에 들어감. 실패하면 false (주문서를 쓰지 않음)
	private static boolean quiet = false;
	private static int lastStars = 0;

	private static void effects( Hero hero, int stars ){
		hero.sprite.operate( hero.pos );
		CellEmitter.get( hero.pos ).burst( Speck.factory( Speck.LIGHT ), 6 + 2 * stars );
		CellEmitter.center( hero.pos ).burst( Speck.factory( Speck.STAR ), 3 + 2 * stars );
		Sample.INSTANCE.play( Assets.Sounds.READ );
		Sample.INSTANCE.play( stars >= 4 ? Assets.Sounds.LEVELUP : Assets.Sounds.CHARMS, 1f, 0.9f + 0.1f * stars );
	}

	//주문서 n장을 한꺼번에: 실제로 소환한 수를 돌려줌. 결과는 별마다 모아 한 줄로
	public static int summonMany( Hero hero, int n ){
		int[] got = new int[MAX_STARS + 1];
		int done = 0, best = 0;
		quiet = true;
		try {
			for (int i = 0; i < n; i++){
				if (!summon( hero )) break;
				got[lastStars]++;
				best = Math.max( best, lastStars );
				done++;
			}
		} finally {
			quiet = false;
		}
		if (done == 0) return 0;
		effects( hero, best );
		StringBuilder sb = new StringBuilder();
		for (int s = MAX_STARS; s >= 1; s--){
			if (got[s] <= 0) continue;
			if (sb.length() > 0) sb.append( " · " );
			sb.append( Messages.get( Summoning.class, "many_part", s, got[s] ) );
		}
		GLog.p( Messages.get( Summoning.class, "many", done, sb.toString() ) );
		return done;
	}

	public static boolean summon( Hero hero ){
		TamingCapsule cap = TamingCapsule.get();
		if (cap == null){
			GLog.w( Messages.get( Summoning.class, "no_capsule" ) );
			return false;
		}
		if (cap.count() >= cap.slots()){
			GLog.w( Messages.get( Summoning.class, "full", cap.slots() ) );
			return false;
		}
		SummonTome ring = SummonTome.equipped( hero );
		SummonTome tome = ring != null ? ring : SummonTome.held( hero );
		int stars = rollStars( ring == null ? 0 : ring.mastery() );
		Class<? extends com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonMob> species;
		if (stars == MAX_STARS){
			//5성은 한 번 나온 전설이 다시 나오지 않음 (지금 책에 있는 5성 종도 뺌). 다 나왔으면 4성으로
			java.util.HashSet<String> skip = new java.util.HashSet<>();
			if (tome != null) skip.addAll( tome.legends() );
			for (Mob o : cap.partners()) if (stars( o ) == MAX_STARS) skip.add( o.getClass().getName() );
			species = com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonMob.random( stars, skip );
			if (species == null){
				stars = MAX_STARS - 1;
				species = com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonMob.random( stars );
			} else if (tome != null){
				tome.legends().add( species.getName() );
			}
		} else {
			species = com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonMob.random( stars );
		}
		int lvl = TamerPartner.wildLevel( Math.max( 1, Math.min( 25, Dungeon.depth ) ) );
		Mob m = TamerPartner.create( species, lvl, cap.newUid(), null, false, null );
		if (m == null) return false;
		TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
		b.stars = stars;
		b.refreshHT();
		m.HP = m.HT;
		cap.stored.add( m );

		lastStars = stars;
		String line = Messages.get( Summoning.class, "summoned", stars, m.name(), b.level );
		if (quiet){
			//여러 장을 한꺼번에: 5성만 따로 알리고 나머지는 summonMany가 모아서 알림
			if (stars >= MAX_STARS) GLog.h( line );
		} else {
			effects( hero, stars );
			if (stars >= 4) GLog.h( line ); else GLog.p( line );
		}
		if (ring != null) ring.onSummon( hero );
		cap.updateQuickslot();
		return true;
	}

	// ───────────────────────── 역소환 ─────────────────────────

	//역소환할 수 있는 별 (5성 전설은 안 됨)
	public static final int UNSUMMON_MAX = 4;

	public static boolean canUnsummon( Mob m ){
		int s = stars( m );
		return s >= 1 && s <= UNSUMMON_MAX;
	}

	//소환수를 돌려보내고 그 별의 시공의 결정을 하나씩 얻음
	public static void unsummon( TamingCapsule cap, Hero hero, List<Mob> ms ){
		int[] got = new int[MAX_STARS + 1];
		int n = 0;
		for (Mob m : ms){
			if (!canUnsummon( m ) || !cap.partners().contains( m )) continue;
			int s = stars( m );
			if (TamerPartner.activePartners().contains( m )){
				CellEmitter.get( m.pos ).burst( Speck.factory( Speck.LIGHT ), 6 );
				cap.stow( m );
			}
			cap.stored.remove( m );
			got[s]++; n++;
			//특성 '결정의 메아리': 점수마다 20% 확률로 같은 별의 결정 하나 더
			int ce = hero.pointsInTalent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.CRYSTAL_ECHO );
			if (ce > 0 && Random.Float() < 0.2f * ce) got[s]++;
		}
		if (n == 0) return;
		for (int s = 1; s <= UNSUMMON_MAX; s++){
			if (got[s] <= 0) continue;
			TimeCrystal.give( hero, s, got[s] );
		}
		StringBuilder sb = new StringBuilder();
		for (int s = 1; s <= UNSUMMON_MAX; s++){
			if (got[s] <= 0) continue;
			if (sb.length() > 0) sb.append( ", " );
			sb.append( Messages.get( Summoning.class, "crystal_part", s, got[s] ) );
		}
		GLog.p( Messages.get( Summoning.class, "unsummoned", n, sb.toString() ) );
		Sample.INSTANCE.play( Assets.Sounds.TELEPORT, 0.8f, 0.8f );
		if (hero.sprite != null) hero.sprite.emitter().burst( Speck.factory( Speck.STAR ), Math.min( 12, 3 + n ) );
		cap.updateQuickslot();
	}

	// ───────────────────────── 승급 ─────────────────────────

	//1·2성은 연금술 에너지만으로도 올릴 수 있음 (3성부터는 0 = 에너지로는 못 올림)
	public static int energyCost( int stars ){
		return stars == 1 ? 8 : stars == 2 ? 16 : 0;
	}

	//합칠 때 필요한 같은 별 소환수 수 (고른 한 마리 포함)
	public static int copiesNeeded( int stars ){
		return stars >= 3 ? 3 : 2;
	}

	//재료가 될 수 있는 소환수: 같은 별의 다른 소환수 (나와 있는 것도 됨)
	public static ArrayList<Mob> materials( TamingCapsule cap, Mob m ){
		ArrayList<Mob> out = new ArrayList<>();
		int s = stars( m );
		if (cap == null || s <= 0) return out;
		for (Mob o : cap.partners()) if (o != m && stars( o ) == s) out.add( o );
		return out;
	}

	public static boolean canAscend( Mob m ){
		int s = stars( m );
		return s > 0 && s < MAX_STARS;
	}

	public static void ascend( TamingCapsule cap, Mob m, List<Mob> mats, int energy ){
		ascend( cap, m, mats, energy, 0 );
	}

	//별 하나 올림. mats = 재료 소환수(사라짐), energy = 쓰는 연금술 에너지, crystals = 재료로 쓰는 같은 별 시공의 결정 수
	public static void ascend( TamingCapsule cap, Mob m, List<Mob> mats, int energy, int crystals ){
		TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
		if (cap == null || b == null || !canAscend( m )) return;
		if (energy > Dungeon.energy) return;
		for (Mob o : mats){
			if (o == m || stars( o ) != b.stars) return;
		}
		if (crystals > 0 && !TimeCrystal.consume( Dungeon.hero, b.stars, crystals )) return;
		Dungeon.energy -= energy;
		int bestLvl = b.level;
		for (Mob o : mats){
			TamerPartner.Bond ob = o.buff( TamerPartner.Bond.class );
			if (ob != null) bestLvl = Math.max( bestLvl, ob.level );
			if (TamerPartner.activePartners().contains( o )) cap.stow( o );
			cap.stored.remove( o );
		}
		int from = b.stars;
		b.stars++;
		//재료 가운데 레벨이 더 높은 것이 있으면 그 레벨을 이어받고, 재료 하나마다 훈련 점수 1
		if (bestLvl > b.level){
			b.level = Math.min( bestLvl, TamerPartner.MAX_LEVEL );
			b.exp = 0;
		}
		b.tp += mats.size() + crystals;
		b.refreshHT();
		m.HP = m.HT;
		if (m.sprite != null && m.sprite.parent != null && TamerPartner.activePartners().contains( m )){
			CellEmitter.get( m.pos ).burst( Speck.factory( Speck.STAR ), 8 + 2 * b.stars );
			CellEmitter.get( m.pos ).burst( Speck.factory( Speck.LIGHT ), 10 );
			m.sprite.showStatus( 0xFFE070, Messages.get( Summoning.class, "stars_short", b.stars ) );
		}
		Sample.INSTANCE.play( Assets.Sounds.LEVELUP, 1f, 0.8f + 0.1f * b.stars );
		GLog.p( Messages.get( Summoning.class, "ascended", m.name(), from, b.stars ) );
		cap.updateQuickslot();
	}

	// ───────────────────────── 진화 ─────────────────────────

	//지금 별로 될 수 있는 같은 계통의 상위 소환수 (SummonMob.LINE)
	public static ArrayList<Class<? extends com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonMob>> evolutions( Mob m, int stars ){
		if (!(m instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonMob)) return new ArrayList<>();
		return com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonMob.evolutions( m.getClass(), stars );
	}

	//별·레벨·경험치·기술·훈련 점수는 그대로, 모습·능력치·특성만 바뀜. 새 모습을 돌려줌
	public static Mob evolve( TamingCapsule cap, Mob m, Class<? extends Mob> to ){
		if (cap == null || !cap.partners().contains( m ) || !evolutions( m, stars( m ) ).contains( to )) return null;
		return cap.evolve( m, to, TamerPartner.nativeLevel( Reflection.newInstance( to ) ) );
	}
}
