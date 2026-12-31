/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 어나더 전사 '기사단장'의 특성 (12-25)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero;

import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.KnightGuard;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Posture;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Swordsmanship;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vulnerable;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Weakness;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.knight.StanceUnity;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordStyle;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.SwordStyleFX;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.MissileWeapon;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

// 공용 특성과 근위 검술 특성은 자세마다 효과가 다름 (12-31, 사용자 요청: 공격 자세에서도 쓸 수 있게). 묻는 것은 언제나 on( hero, 공격인지 ) — 검성은 두 자세의 효과를 함께 누림
// T1 야전 식사 · 인장의 맹세 · 기선 제압 · 굳건한 자세
// T2 응수 · 빠른 전환 · 전장의 호흡 · 중갑 숙련 · 집중 유지
// T3 불굴 · 지휘관의 위압 / 남부 연격의 극치·파고들기·바람 가르기 / 동방 깊은 납도·잔심·칼끝의 고요 / 근위 철벽의 서약·근위의 방패·엄중한 응징 / 서부 양손의 조율·공명하는 칼날·되돌아오는 칼날 / 변경 짓누르는 무게·넓은 칼날·산울림 / 검성 무극의 응수·겹겹의 검막·검의 극의
public class KnightTalents {

	private static int pts( Hero h, Talent t ){
		return h == null ? 0 : h.pointsInTalent( t );
	}

	//특성 점수: 그 자세를 취하고 있을 때만
	private static int on( Hero h, Talent t, boolean attack ){
		int p = pts( h, t );
		Swordsmanship s = p <= 0 ? null : Swordsmanship.of( h );
		return s != null && (attack ? s.attacking() : s.guarding()) ? p : 0;
	}

	private static void rouse( Hero hero, int amount ){
		Swordsmanship s = Swordsmanship.of( hero );
		if (s != null && amount > 0) s.gainMomentum( amount );
	}

	private static void refill( Hero hero, int amount ){
		KnightGuard g = hero.buff( KnightGuard.class );
		int n = g == null || amount <= 0 ? 0 : g.refill( amount );
		if (n > 0 && hero.sprite != null) hero.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( n ), FloatingText.SHIELDING );
	}

	//야전 식사: 음식을 먹으면 — 공격: 기세 2/4 · 방어: 인장의 방어막이 최대치의 절반/전부만큼 참
	public static void onFoodEaten( Hero hero ){
		rouse( hero, 2 * on( hero, Talent.FIELD_MEAL, true ) );
		int p = on( hero, Talent.FIELD_MEAL, false );
		KnightGuard g = hero.buff( KnightGuard.class );
		if (p > 0 && g != null) refill( hero, (int) Math.ceil( g.maxShield() * 0.5f * p ) );
	}

	//인장의 맹세: 인장의 방어막 최대치 +2/3
	public static int sealBonus( Hero hero ){
		int p = pts( hero, Talent.SEAL_OATH );
		return p <= 0 ? 0 : 1 + p;
	}

	//공격 자세: 방어막이 남아 있으면 근접 피해 +1/2 · 방어 자세: 방어막이 25/50% 빨리 참
	public static float sealHaste( Hero hero ){ return 1f + 0.25f * on( hero, Talent.SEAL_OATH, false ); }

	//근접 공격에 그대로 더하는 피해 (Hero.damageRoll): 인장의 맹세와 중갑 숙련의 공격 자세
	public static int flatDamage( Hero hero ){
		if (hero.belongings.attackingWeapon() instanceof MissileWeapon) return 0;
		int n = 0;
		KnightGuard g = hero.buff( KnightGuard.class );
		if (g != null && g.shielding() > 0) n += on( hero, Talent.SEAL_OATH, true );
		int p = on( hero, Talent.HEAVY_TRAINING, true );
		if (p > 0 && hero.belongings.armor() != null) n += Random.NormalIntRange( 0, (hero.belongings.armor().tier * p + 1) / 2 );
		return n;
	}

	//기선 제압: 체력이 가득 찬 적을 맞히면 — 공격: 기세 +1/2 · 방어: 집중까지 2/3턴 단축
	public static int openingBlow( Hero hero, Char enemy ){ return enemy.HP >= enemy.HT ? on( hero, Talent.OPENING_BLOW, true ) : 0; }
	public static int openingGuard( Hero hero, Char enemy ){
		int p = enemy.HP >= enemy.HT ? on( hero, Talent.OPENING_BLOW, false ) : 0;
		return p <= 0 ? 0 : 1 + p;
	}

	//굳건한 자세: 공격 자세의 피해 증가와 방어 자세의 피해 감소 +5/10%p
	public static float firmStance( Hero hero ){ return 0.05f * pts( hero, Talent.FIRM_STANCE ); }

	//응수: 방어 자세에서 튕겨 낸 뒤의 다음 근접 공격 피해 +20/40% · 공격 자세에서 적에게 맞은 뒤의 다음 근접 공격 피해 +15/30%
	public static float riposte( Hero hero ){ return 0.2f * pts( hero, Talent.ANSWERING_BLADE ); }
	public static float payback( Hero hero ){ return 0.15f * pts( hero, Talent.ANSWERING_BLADE ); }

	//빠른 전환: 방어 자세로 바꾸는 즉시 집중, 공격 자세로 바꾸는 즉시 기세 +2 (저마다 다시 되기까지 20/12턴). 0이면 특성 없음
	public static final int QUICK_MOMENTUM = 2;
	public static int quickStance( Hero hero ){
		int p = pts( hero, Talent.QUICK_STANCE );
		return p <= 0 ? 0 : 28 - 8 * p;
	}

	//전장의 호흡: 적을 처치하면 — 공격: 기세 +1/2 (검술 기술과 오의로 처치한 것은 빼고 — 여럿을 쓸어버려 기세를 모두 되찾지 못하게) · 방어: 인장의 방어막 2/4
	public static void onKill( Hero hero ){
		Swordsmanship s = Swordsmanship.of( hero );
		if (s != null && !s.art) rouse( hero, on( hero, Talent.BATTLE_BREATH, true ) );
		refill( hero, 2 * on( hero, Talent.BATTLE_BREATH, false ) );
	}

	//중갑 숙련: 방어 자세에서 방어력이 0~(갑옷 티어 x1/x2) · 공격 자세에서 근접 피해가 0~(갑옷 티어의 절반/티어) (flatDamage)
	public static int armorBonus( Hero hero ){
		int p = on( hero, Talent.HEAVY_TRAINING, false );
		if (p <= 0 || hero.belongings.armor() == null) return 0;
		return Random.NormalIntRange( 0, hero.belongings.armor().tier * p );
	}

	//집중 유지: 방어 자세에서 집중이 차는 데 걸리는 턴 -1/2 · 공격 자세에서 기본 근접 공격이 4/3번 적중할 때마다 기세 +1 (0이면 특성 없음)
	public static int focusHaste( Hero hero ){ return pts( hero, Talent.KEEN_FOCUS ); }
	public static int keenHits( Hero hero ){
		int p = on( hero, Talent.KEEN_FOCUS, true );
		return p <= 0 ? 0 : 5 - p;
	}

	//불굴: 쓰러질 순간을 버티면 — 방어: 최대 체력의 15/25/35% 방어막 · 공격: 10/15/20% 방어막과 기세 +2/4/6
	public static void onHeld( Hero hero ){
		int p = pts( hero, Talent.INDOMITABLE );
		if (p <= 0) return;
		boolean guard = on( hero, Talent.INDOMITABLE, false ) > 0;
		rouse( hero, 2 * on( hero, Talent.INDOMITABLE, true ) );
		int n = Math.round( hero.HT * (guard ? 0.05f + 0.1f * p : 0.05f + 0.05f * p) );
		Buff.affect( hero, Barrier.class ).incShield( n );
		if (hero.sprite != null) hero.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( n ), FloatingText.SHIELDING );
	}

	//지휘관의 위압: 검술 기술에 맞은 적 — 공격: 취약 2/3/4턴 · 방어: 약화 2/4/6턴
	public static void onArtHit( Hero hero, Char enemy ){
		if (!enemy.isAlive()) return;
		int a = on( hero, Talent.COMMANDING_PRESENCE, true ), g = on( hero, Talent.COMMANDING_PRESENCE, false );
		if (a > 0) Buff.prolong( enemy, Vulnerable.class, 1f + a );
		if (g > 0) Buff.prolong( enemy, Weakness.class, 2f * g );
	}

	// ── 남부 쾌검술
	//연격의 극치: 연격 최대 +1/2/3
	public static int flurryBonus( Hero hero ){ return pts( hero, Talent.FLURRY_PEAK ); }
	//파고들기: 질풍 보법 거리 +1/2/3
	public static int stepBonus( Hero hero ){ return pts( hero, Talent.DIVE_IN ); }
	//바람 가르기: 연격이 최대로 쌓인 동안 근접 공격이 방어력의 20/35/50%를 무시
	public static float windCut( Hero hero ){
		int p = pts( hero, Talent.WIND_CUT );
		Swordsmanship s = p <= 0 ? null : Swordsmanship.of( hero );
		float cut = s != null && s.flurry() >= s.flurryCap() ? 0.05f + 0.15f * p : 0f;
		//공방일체의 맹공세도 방어력을 무시 (남은 방어력에 다시 곱함)
		return 1f - (1f - cut) * (1f - StanceUnity.pierce( hero ));
	}

	// ── 동방 발도술
	//깊은 납도: 거합 최대 +1/2/3
	public static int iaiBonus( Hero hero ){ return pts( hero, Talent.DEEP_SHEATH ); }
	//잔심: 적을 처치하면 거합 1/2/3이 남음
	public static int lingering( Hero hero ){ return pts( hero, Talent.LINGERING_MIND ); }
	//칼끝의 고요: 거합이 최대일 때 회피 +20/35/50%
	public static float stillBlade( Hero hero ){
		int p = pts( hero, Talent.STILL_BLADE );
		return p <= 0 ? 0f : 0.05f + 0.15f * p;
	}

	// ── 왕실 근위 검술
	//철벽의 서약: 방어 자세에서 쓰면 철벽 지속 +1/2/3턴 · 공격 자세에서 쓰면 철벽 동안 근접 피해 +10/20/30%
	public static int bulwarkTurns( Hero hero ){ return 3 + on( hero, Talent.BULWARK_OATH, false ); }
	public static float bulwarkPower( Hero hero ){ return 0.1f * on( hero, Talent.BULWARK_OATH, true ); }
	//근위의 방패: 방패의 서약의 방어막(OathShield, 세 겹까지)이 참 — 방어: 튕겨 낼 때마다 1/2/3 x (1 + 레벨/10) · 공격: 기본 근접 공격이 적중할 때마다 1/2/3
	public static int kingsShield( Hero hero, boolean attack ){
		int p = on( hero, Talent.ROYAL_SHIELD, attack );
		return attack ? p : p * (1 + hero.lvl / 10);
	}
	//엄중한 응징: 방어 자세의 되받아치기 +10/20/30%p · 공격 자세의 응징 피해 +10/20/30%
	public static float ironOath( Hero hero ){ return 0.1f * on( hero, Talent.STERN_JUDGMENT, false ); }
	public static float sternBlow( Hero hero ){ return 1f + 0.1f * on( hero, Talent.STERN_JUDGMENT, true ); }

	// ── 변경 중검술
	//짓누르는 무게: 자세가 무너진 적에게 주는 피해 +10/20/30%
	public static float crushing( Hero hero, Char enemy ){
		return enemy.buff( Posture.Toppled.class ) != null ? 1f + 0.1f * pts( hero, Talent.CRUSHING_WEIGHT ) : 1f;
	}
	//넓은 칼날: 평타가 대상의 양옆 적에게도 피해의 20/35/50%
	public static float wideBlade( Hero hero ){
		int p = pts( hero, Talent.WIDE_BLADE );
		return p <= 0 ? 0f : 0.05f + 0.15f * p;
	}
	//산울림: 자세가 무너질 때 둘레의 적에게 (2+레벨/5)씩 1/2/3배의 피해를 주고 자세를 한 칸 무너뜨림
	public static void onTopple( Hero hero, Char enemy ){
		int p = pts( hero, Talent.MOUNTAIN_ECHO );
		if (p <= 0) return;
		SwordStyleFX.shock( enemy.sprite, SwordStyle.HEAVY.color );
		for (int i : PathFinder.NEIGHBOURS8){
			Char o = Actor.findChar( enemy.pos + i );
			if (o == null || o == hero || !Char.foeTarget( o )) continue;
			o.damage( p * (2 + hero.lvl / 5), hero );
			Posture.shake( hero, o, 1 );
		}
	}

	// ── 검성
	//무극의 응수: 되받아치기의 위력 +20/40/60%p
	public static float saintRiposte( Hero hero ){ return 0.2f * pts( hero, Talent.SAINT_RIPOSTE ); }
	//겹겹의 검막: 검막이 튕겨 내는 횟수 +1/2/3
	public static int veilBonus( Hero hero ){ return pts( hero, Talent.LAYERED_VEIL ); }
	//검의 극의: 검성의 기술 피해 +10/20/30%
	public static float swordTruth( Hero hero ){ return 1f + 0.1f * pts( hero, Talent.SWORD_TRUTH ); }

	// ── 서부 쌍검술
	//양손의 조율: 강화가 낮은 무기가 높은 쪽을 따라가는 정도 50% → 65/80/100%
	public static float twinTuning( Hero hero ){
		int p = pts( hero, Talent.TWIN_TUNING );
		return p >= 3 ? 1f : 0.5f + 0.15f * p;
	}
	//공명하는 칼날: 양손에 무기를 든 동안 마법 부여의 발동 확률 +20/35/50%
	public static float resonance( Hero hero ){
		if (hero.subClass != HeroSubClass.TWIN_BLADES) return 0f;
		int p = pts( hero, Talent.RESONANT_BLADES );
		Swordsmanship s = p <= 0 ? null : Swordsmanship.of( hero );
		return s != null && s.twin() ? 0.05f + 0.15f * p : 0f;
	}
	//되돌아오는 칼날: 칼날 던지기의 거리 +1/2/3, 돌아오며 한 번 더 벨 때의 피해 30/50/70%
	public static int throwBonus( Hero hero ){ return pts( hero, Talent.RETURNING_BLADE ); }
	public static float returning( Hero hero ){
		int p = pts( hero, Talent.RETURNING_BLADE );
		return p <= 0 ? 0f : 0.1f + 0.2f * p;
	}
}
