/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 어나더 마법사 '마도사'의 특성 (12-25)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero;

import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Hunger;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Mana;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vulnerable;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.magus.ManaRelease;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.School;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast;
import com.shatteredpixel.shatteredpixeldungeon.effects.MageFX;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;

// T1 마력의 만찬 · 간결한 술식 · 마력 회수 · 두꺼운 막
// T2 넓은 그릇 · 도약의 여파 · 깊은 상처 · 명상 · 겹친 마탄
// T3 과부하 · 마력 치환 / 전직 학파 심화 · 능숙한 시전 · 학파의 극의
public class MagusTalents {

	private static int pts( Hero h, Talent t ){
		return h == null ? 0 : h.pointsInTalent( t );
	}

	private static void gain( Hero hero, int amount ){
		Mana m = Mana.of( hero );
		if (m == null || amount <= 0) return;
		m.gain( amount );
		if (hero.sprite != null) hero.sprite.showStatus( 0x6CC8FF, Messages.get( MagusTalents.class, "mana", amount ) );
	}

	//마력의 만찬: 음식을 먹으면 마나 10/16
	public static void onFoodEaten( Hero hero ){
		int p = pts( hero, Talent.MANA_FEAST );
		if (p > 0) gain( hero, 4 + 6 * p );
	}

	//간결한 술식: 무색 마법의 마나 소모 -1/-2 · 능숙한 시전: 학파 마법의 마나 소모 -8/16/24%
	public static int cost( Hero hero, MageSpell s ){
		float c = s.school == null ? s.baseCost - pts( hero, Talent.TERSE_FORMULA ) : s.baseCost * (1f - 0.08f * pts( hero, Talent.DEFT_CASTING ));
		//수류학파의 고유 효과: 물 위에 서 있으면 마나를 덜 씀
		if (s.school == School.WATER && MageCast.onWater( hero )) c *= 1f - Math.min( 0.5f, MageCast.WATER_SAVE * schoolMult( hero ) );
		//월광학파의 고유 효과: 초승달이면 마나를 덜 씀
		c *= com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageMoon.costMult( hero );
		//대마법사: 원소를 바꿔 가며 쓰면 덜 씀
		c *= com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageGrand.costMult( hero, s );
		return Math.max( 1, Math.round( c * ManaRelease.costMult( hero ) ) );
	}

	//마력 회수: 마법으로 적을 처치하면 마나 2/4
	public static void onSpellKill( Hero hero, Char enemy ){
		int p = pts( hero, Talent.MANA_RECLAIM );
		if (p > 0) gain( hero, 2 * p );
		ManaRelease.onKill( hero );
	}

	//두꺼운 막: 마나 아머를 쓰면 방어막 4/7
	public static int armorShield( Hero hero ){
		int p = pts( hero, Talent.THICK_FILM );
		return p <= 0 ? 0 : 1 + 3 * p;
	}

	//넓은 그릇: 최대 마나 +10/20
	public static int extraMana( Hero hero ){ return 10 * pts( hero, Talent.WIDE_VESSEL ); }

	//도약의 여파: 블링크로 떠난 자리가 터져 인접한 적에게 매직 미사일의 50/100% 피해, 1/2타일 밀쳐 냄
	public static int blinkWake( Hero hero ){ return pts( hero, Talent.BLINK_KNACK ); }

	//깊은 상처: 매직 슬래시에 맞은 적 취약 2/4턴
	public static void onSlash( Hero hero, Char enemy ){
		int p = pts( hero, Talent.DEEP_GASH );
		if (p > 0) Buff.prolong( enemy, Vulnerable.class, 2f * p );
	}

	//명상: 적이 보이지 않으면 마나 회복 +25/50%
	public static float regenMult( Hero hero ){
		int p = pts( hero, Talent.STILL_MIND );
		return p > 0 && hero.visibleEnemies() == 0 ? 1f + 0.25f * p : 1f;
	}

	//겹친 마탄: 매직 미사일이 맞으면 15/30% 확률로 절반 위력의 한 발 더
	public static float echoChance( Hero hero ){ return 0.15f * pts( hero, Talent.TWIN_MISSILE ); }

	//과부하: 마나가 70% 이상 남아 있으면 마법 피해 +6/12/18%  ·  학파 심화: 학파 마법 피해 +5/10/15%
	public static float damageMult( Hero hero, MageSpell s ){
		float m = 1f;
		if (hero == null) return m;
		Mana mana = Mana.of( hero );
		int o = pts( hero, Talent.MANA_OVERLOAD );
		if (o > 0 && mana != null && mana.current() + s.cost( hero ) >= 0.7f * mana.max()) m += 0.06f * o;
		if (s.school != null) m += 0.05f * pts( hero, Talent.SCHOOL_MASTERY );
		return (m + ManaRelease.damageBonus( hero )) * MageCast.bareMult( hero );
	}

	//학파의 극의: 학파의 고유 효과 +25/50/75%
	public static float schoolMult( Hero hero ){ return 1f + 0.25f * pts( hero, Talent.SCHOOL_ESSENCE ); }

	public static void onCast( Hero hero, MageSpell s ){}

	//마력 치환: 체력이 절반 이하일 때 받는 피해의 15/30/45%를 마나로 대신 받음 (피해 1마다 마나 1)
	public static int onHeroDamaged( Hero hero, int dmg, Object src ){
		dmg = com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageFree.ward( hero, dmg, src );   //주문 방벽
		int p = pts( hero, Talent.MANA_SHUNT );
		Mana m = Mana.of( hero );
		if (p <= 0 || dmg <= 1 || m == null || src instanceof Hunger || hero.HP > hero.HT / 2) return dmg;
		int used = m.drain( Math.round( dmg * 0.15f * p ) );
		if (used > 0 && hero.sprite != null) MageFX.motes( hero.sprite, 4, 0x6CC8FF );
		return dmg - used;
	}
}
