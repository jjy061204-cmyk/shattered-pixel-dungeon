/*
 * Shattered Pixel Dungeon 모드: 어나더 마스터의 평행세계 장비
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.gacha;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Chill;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Cripple;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Paralysis;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Slow;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.Lightning;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.ChipMail;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.ClockworkArmor;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.HighRollerSuit;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.PokerFace;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.RavenMail;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.RivetArmor;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.StormPlate;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfBlastWave;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.AceOfSpades;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.DealersRake;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.DiceMace;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.DoubleOrNothing;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.DuskHalberd;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.EngineBlade;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.FurnaceAxe;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.GearSaw;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.JackpotHammer;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.LuckySeven;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.PistonGauntlet;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.PistonHammer;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.PressureLance;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.QueenOfHearts;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.RouletteShield;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.RoyalFlush;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.ShadeStiletto;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.StormAegis;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.StormlordBlade;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.RavenBlade;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.ThunderJavelin;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

//어나더 마스터의 4·5성 장비는 '평행세계'에서 흘러든 같은 이름의 다른 물건.
//원래 효과를 뒤튼 효과를 가짐 (마스터의 변형 장비 = Item.masterForged). 모든 효과는 여기 한곳에 모음.
// 무기: proc 맨 앞에서 onHit (super.proc 앞), 갑옷: super.proc 뒤에 onDefend
public class ParallelGear {

	public static final int VOID = 0xC890FF;   //글씨 빛깔 (자수정)
	public static final int RED_BOLT = 0xFF3048;   //적뢰: 반투명한 붉은 번개

	private static boolean boss( Char ch ){
		return Char.hasProp( ch, Char.Property.BOSS ) || Char.hasProp( ch, Char.Property.MINIBOSS );
	}

	private static boolean foe( Char a, Char b ){
		return b != null && b != a && b.isAlive() && b.alignment != a.alignment && b.alignment != Char.Alignment.NEUTRAL;
	}

	private static void say( Char ch, int color, String key, Object... args ){
		if (ch != null && ch.sprite != null && ch.sprite.visible){
			ch.sprite.showStatus( color, Messages.get( ParallelGear.class, key, args ) );
		}
	}

	private static void shield( Char ch, int amt ){
		if (amt <= 0 || ch == null || !ch.isAlive()) return;
		Buff.affect( ch, Barrier.class ).incShield( amt );
		if (ch.sprite != null) ch.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( amt ), FloatingText.SHIELDING );
	}

	private static void heal( Char ch, int amt ){
		amt = Math.min( amt, ch.HT - ch.HP );
		if (amt <= 0) return;
		ch.HP += amt;
		if (ch.sprite != null) ch.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( amt ), FloatingText.HEALING );
	}

	//공격이 끝난 뒤 끌어당김 (적을 1칸 공격자 쪽으로)
	private static void pullLater( final Char target, final Char user, final Object src ){
		Actor.add( new Actor() {
			{ actPriority = VFX_PRIO; }
			@Override
			protected boolean act() {
				Actor.remove( this );
				if (target.isAlive() && user.isAlive() && Dungeon.level.distance( target.pos, user.pos ) >= 2){
					Ballistica pull = new Ballistica( target.pos, user.pos, Ballistica.MAGIC_BOLT );
					if (pull.dist > 1) WandOfBlastWave.throwChar( target, pull, 1, false, false, src );
				}
				return true;
			}
		} );
	}

	// ───── 무기가 맞혔을 때 (super.proc 앞) ─────
	public static int onHit( Item w, Char attacker, Char defender, int damage ){
		if (w instanceof DiceMace){
			//스네이크 아이즈: 1이 나오면 3배, 2면 1.5배
			int roll = Random.IntRange( 1, 6 );
			if (roll == 1){
				damage = Math.round( damage * 3f );
				say( defender, VOID, "snake_eyes" );
				Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 0.8f, 0.9f );
			} else if (roll == 2){
				damage = Math.round( damage * 1.5f );
				say( defender, 0xE0C8FF, "deuce" );
			}
		} else if (w instanceof DealersRake){
			//역류의 갈퀴: 두 칸 떨어진 적을 1칸 끌어옴
			pullLater( defender, attacker, w );
		} else if (w instanceof JackpotHammer){
			//역 잭팟: 셋 다 다르면 1.4배, 셋이 같으면 붕괴 — 둘레 적 모두에게 3배
			int a = Random.Int( 6 ), b = Random.Int( 6 ), c = Random.Int( 6 );
			if (a == b && b == c){
				damage = Math.round( damage * 3f );
				for (int n : PathFinder.NEIGHBOURS8){
					Char ch = Actor.findChar( defender.pos + n );
					if (foe( attacker, ch )) ch.damage( damage, w );
				}
				say( defender, VOID, "collapse" );
				Sample.INSTANCE.play( Assets.Sounds.BLAST, 1f, 1.2f );
			} else if (a != b && b != c && a != c){
				damage = Math.round( damage * 1.4f );
				say( defender, 0xE0C8FF, "scatter" );
			}
		} else if (w instanceof RoyalFlush){
			//퍼스트 플러시: 처음 맞히는 적에게 2.5배
			if (defender.id() != w.parCount){
				w.parCount = defender.id();
				damage = Math.round( damage * 2.5f );
				say( defender, VOID, "first_flush" );
			}
		} else if (w instanceof AceOfSpades){
			//오프닝 에이스: 체력이 75% 이상인 적에게 30% 확률로 2.5배
			if (defender.HP >= defender.HT * 0.75f && Random.Float() < Gacha.luck( w, 0.30f )){
				damage = Math.round( damage * 2.5f );
				say( defender, VOID, "opening" );
			}
		} else if (w instanceof QueenOfHearts){
			//수호의 하트 퀸: 준 피해의 15%를 보호막으로
			int dealt = Math.min( damage, defender.HP + defender.shielding() );
			shield( attacker, Math.round( dealt * 0.15f ) );
		} else if (w instanceof DoubleOrNothing){
			//올 오어 낫싱: 20% 4배, 아니면 0.75배
			if (Random.Float() < Gacha.luck( w, 0.20f )){
				damage = Math.round( damage * 4f );
				say( defender, VOID, "all" );
				Sample.INSTANCE.play( Assets.Sounds.GOLD, 0.8f, 1.1f );
			} else {
				damage = Math.round( damage * 0.75f );
			}
		} else if (w instanceof RouletteShield){
			//축복의 룰렛: 빨강 = 자신 회복, 검정 = 자신 보호막, 초록 0 = 3배 + 적 2턴 마비(보스 제외)
			int spin = Random.Int( 37 );
			if (spin == 0){
				damage = Math.round( damage * 3f );
				if (!boss( defender )) Buff.prolong( defender, Paralysis.class, 2f );
				say( defender, 0x5AE07A, "green" );
			} else if (spin <= 18){
				heal( attacker, Math.max( 1, Math.round( attacker.HT * 0.04f ) ) );
			} else {
				shield( attacker, 3 + w.buffedLvl() );
			}
		} else if (w instanceof LuckySeven){
			//세븐 카운트: 일곱 번째 공격마다 반드시 4배(보스 2배)
			w.parCount++;
			if (w.parCount >= 7){
				w.parCount = 0;
				damage = Math.round( damage * (boss( defender ) ? 2f : 4f) );
				say( defender, VOID, "seven" );
				Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 1f, 1.1f );
			}
			w.updateQuickslot();
		} else if (w instanceof RavenBlade){
			//까마귀 부리: 30% 확률로 2턴 실명
			if (Random.Float() < Gacha.luck( w, 0.30f )){
				Buff.prolong( defender, Blindness.class, 2f );
				say( defender, VOID, "peck" );
			}
		} else if (w instanceof StormlordBlade){
			//적뢰 군주: 20% 붉은 벼락 — 피해 +50%, 1턴 마비(보스 제외), 번개는 튀지 않음
			if (damage > 0 && Random.Float() < Gacha.luck( w, 0.20f )){
				damage += Math.round( damage * 0.5f );
				if (!boss( defender )) Buff.prolong( defender, Paralysis.class, 1f );
				bolt( defender );
			}
		} else if (w instanceof DuskHalberd){
			//여명의 할버드: 쓰러뜨리면 최대 체력 10% 회복
			if (damage >= defender.HP + defender.shielding()){
				heal( attacker, Math.max( 1, Math.round( attacker.HT * 0.10f ) ) );
			}
		} else if (w instanceof ThunderJavelin){
			//적뢰 연쇄: 25% 확률로 3칸 안의 다른 적 하나에게 같은 피해
			if (Random.Float() < Gacha.luck( w, 0.25f )){
				for (Char ch : Actor.chars()){
					if (!foe( attacker, ch ) || ch == defender) continue;
					if (Dungeon.level.distance( defender.pos, ch.pos ) > 3) continue;
					ch.damage( damage, w );
					if (defender.sprite != null && ch.sprite != null){
						defender.sprite.parent.addToFront( new Lightning( defender.sprite.center(), ch.sprite.center(), null ).tint( RED_BOLT, 0.65f ) );
					}
					Sample.INSTANCE.play( Assets.Sounds.LIGHTNING );
					break;
				}
			}
		} else if (w instanceof StormAegis){
			//적뢰 방벽: 25% 확률로 자신에게 보호막
			if (Random.Float() < Gacha.luck( w, 0.25f )){
				shield( attacker, 4 + 2 * w.buffedLvl() );
			}
		} else if (w instanceof ShadeStiletto){
			//백주의 송곳: 알아챈 적에게 1.35배 (기습은 보통)
			if (!(defender instanceof Mob && ((Mob) defender).surprisedBy( attacker, true ))){
				damage = Math.round( damage * 1.35f );
			}
		} else if (w instanceof PistonHammer){
			//녹청 증기 망치: 세 번째 공격마다 자신 둘레 적 모두에게 같은 피해
			w.parCount++;
			if (w.parCount >= 3){
				w.parCount = 0;
				for (int n : PathFinder.NEIGHBOURS8){
					Char ch = Actor.findChar( attacker.pos + n );
					if (foe( attacker, ch ) && ch != defender) ch.damage( damage, w );
				}
				if (attacker.sprite != null) attacker.sprite.emitter().burst( Speck.factory( Speck.STEAM ), 10 );
				say( defender, 0x8FE8D8, "steam" );
				Sample.INSTANCE.play( Assets.Sounds.GAS, 0.8f, 1.2f );
			}
			w.updateQuickslot();
		} else if (w instanceof GearSaw){
			//녹청 톱니검: 30% 확률로 3턴 불구
			if (Random.Float() < Gacha.luck( w, 0.30f )){
				Buff.prolong( defender, Cripple.class, 3f );
				say( defender, 0x8FE8D8, "jam" );
			}
		} else if (w instanceof EngineBlade){
			//재점화 엔진: 바로 전과 다른 적을 치면 1.3배
			if (defender.id() != w.parCount){
				if (w.parCount != 0) damage = Math.round( damage * 1.3f );
				w.parCount = defender.id();
			}
		} else if (w instanceof PistonGauntlet){
			//더블 피스톤: 20% 확률로 피해 2배
			if (Random.Float() < Gacha.luck( w, 0.20f )){
				damage *= 2;
				say( defender, 0x8FE8D8, "double" );
			}
		} else if (w instanceof FurnaceAxe){
			//푸른 용광로: 30% 확률로 4턴 냉기
			if (Random.Float() < Gacha.luck( w, 0.30f )){
				Buff.prolong( defender, Chill.class, 4f );
				say( defender, 0x9FE0FF, "frost" );
			}
		} else if (w instanceof com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.QuillDagger){
			//이차원 도서관 · 거꾸로 쓴 깃펜: 30% 4턴 약화
			if (Random.Float() < Gacha.luck( w, 0.30f )){
				Buff.prolong( defender, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Weakness.class, 4f );
				say( defender, VOID, "reverse_ink" );
			}
		} else if (w instanceof com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.TomeMace){
			//끝없는 장: 네 번째 공격마다 반드시 3턴 어지러움
			w.parCount++;
			if (w.parCount >= 4){
				w.parCount = 0;
				Buff.prolong( defender, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vertigo.class, 3f );
				say( defender, VOID, "chapter" );
			}
			w.updateQuickslot();
		} else if (w instanceof com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.ForbiddenGrimoire){
			//이계의 금서: 20% 피해 1.25배 + 약화·느려짐·저주 중 하나 4턴
			if (Random.Float() < Gacha.luck( w, 0.20f )){
				damage = Math.round( damage * 1.25f );
				switch (Random.Int( 3 )){
					case 0: Buff.prolong( defender, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Weakness.class, 4f ); break;
					case 1: Buff.prolong( defender, Slow.class, 4f ); break;
					default: Buff.prolong( defender, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Hex.class, 4f ); break;
				}
				say( defender, VOID, "forbidden" );
			}
		} else if (w instanceof com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.CandleStaff){
			//꺼진 촛대: 빛은 그대로, 20% 2턴 실명
			Buff.prolong( attacker, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Light.class, 10f );
			if (Random.Float() < Gacha.luck( w, 0.20f )){
				Buff.prolong( defender, Blindness.class, 2f );
				say( defender, VOID, "snuffed" );
			}
		} else if (w instanceof com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.BookmarkRapier){
			//첫 장: 다친 데 없는 적에게 1.75배
			if (defender.HP >= defender.HT){
				damage = Math.round( damage * 1.75f );
				say( defender, VOID, "first_page" );
			}
		} else if (w instanceof com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.RuneBookmark){
			//두 번 읽기: 25% 피해 1.5배
			if (Random.Float() < Gacha.luck( w, 0.25f )){
				damage = Math.round( damage * 1.5f );
				say( defender, VOID, "reread" );
			}
		} else if (w instanceof com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.PlasmaCutter){
			//외계 함선 · 극저온 커터: 25% 4턴 냉기
			if (Random.Float() < Gacha.luck( w, 0.25f )){
				Buff.prolong( defender, Chill.class, 4f );
				say( defender, 0x9FE0FF, "cryo" );
			}
		} else if (w instanceof com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.GravityDisc){
			//인력 원반: 두 칸 이상 떨어진 적을 1칸 끌어옴
			pullLater( defender, attacker, w );
		} else if (w instanceof com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.PhotonBlade){
			//분광 검: 20% 대상 둘레 적 모두에게 피해 40%
			if (Random.Float() < Gacha.luck( w, 0.20f )){
				ThemeFx.splash( attacker, defender.pos, Math.round( damage * 0.4f ), w, defender );
				say( defender, VOID, "prism" );
			}
		} else if (w instanceof com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.GravityHammer){
			//압착 망치: 25% 3턴 불구 + 3턴 느려짐
			if (Random.Float() < Gacha.luck( w, 0.25f )){
				Buff.prolong( defender, Cripple.class, 3f );
				Buff.prolong( defender, Slow.class, 3f );
				say( defender, VOID, "crush" );
			}
		} else if (w instanceof com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.QuantumSpear){
			//위상 중첩: 15% 피해 2배
			if (Random.Float() < Gacha.luck( w, 0.15f )){
				damage *= 2;
				say( defender, VOID, "superpose" );
			}
		} else if (w instanceof com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.PlasmaGrenade){
			//초신성 수류탄: 2칸 안의 적 모두에게 피해 35%
			ThemeFx.blast( attacker, defender.pos, 2, Math.round( damage * 0.35f ), w, defender );
		} else if (w instanceof PressureLance){
			//역압 랜스: 붙어 있는 적에게 1.5배
			if (Dungeon.level.adjacent( attacker.pos, defender.pos )){
				damage = Math.round( damage * 1.5f );
			}
		}
		return damage;
	}

	private static void bolt( Char ch ){
		if (ch.sprite != null && ch.sprite.visible){
			ch.sprite.parent.addToFront( new Lightning( ch.sprite.center().offset( 0, -16 ), ch.sprite.center(), null ).tint( RED_BOLT, 0.65f ) );
			ch.sprite.showStatus( 0xFF5050, Messages.get( ParallelGear.class, "red_bolt" ) );
		}
		Sample.INSTANCE.play( Assets.Sounds.LIGHTNING );
	}

	// ───── 갑옷이 맞았을 때 (super.proc 뒤) ─────
	public static int onDefend( Item a, Char attacker, Char defender, int damage ){
		if (a instanceof ChipMail){
			//거울칩: 25% 확률로 피해 절반, 막은 만큼 보호막
			if (damage > 1 && Random.Float() < Gacha.luck( a, 0.25f )){
				int half = damage / 2;
				damage -= half;
				shield( defender, half );
			}
		} else if (a instanceof HighRollerSuit){
			//되돌림 연미복: 20% 확률로 절반만 받고, 공격자는 원래 피해를 그대로 받음
			if (damage > 0 && Random.Float() < Gacha.luck( a, 0.20f )){
				if (attacker != null && attacker != defender && attacker.isAlive()) attacker.damage( damage, a );
				damage = damage / 2;
				say( defender, VOID, "rebound" );
			}
		} else if (a instanceof PokerFace){
			//흔들림 없는 철가면: 맞아도 블러프 (다음 공격 1.5배)
			if (damage > 0 && defender instanceof Hero && defender.buff( PokerFace.Bluff.class ) == null){
				Buff.affect( defender, PokerFace.Bluff.class );
				say( defender, VOID, "unshaken" );
			}
		} else if (a instanceof StormPlate){
			//적뢰 판금: 20% 확률로 둘레 적 모두에게 붉은 벼락 (원래 피해의 절반)
			if (Random.Float() < Gacha.luck( a, 0.20f )){
				StormPlate p = (StormPlate) a;
				int dmg = Random.NormalIntRange( p.boltMin(), p.boltMax() ) / 2;
				for (int n : PathFinder.NEIGHBOURS8){
					Char ch = Actor.findChar( defender.pos + n );
					if (!foe( defender, ch )) continue;
					ch.damage( Math.max( 1, dmg ), a );
					if (ch.sprite != null && defender.sprite != null){
						defender.sprite.parent.addToFront( new Lightning( defender.sprite.center(), ch.sprite.center(), null ).tint( RED_BOLT, 0.65f ) );
					}
				}
				Sample.INSTANCE.play( Assets.Sounds.LIGHTNING );
			}
		} else if (a instanceof RivetArmor){
			//은 리벳: 25% 확률로 보호막
			if (Random.Float() < Gacha.luck( a, 0.25f )){
				shield( defender, 4 + a.buffedLvl() );
			}
		} else if (a instanceof com.shatteredpixel.shatteredpixeldungeon.items.armor.ArchivePlate){
			//풀린 봉인: 20% 공격자 1턴 마비(보스 제외)
			if (attacker != null && attacker != defender && attacker.isAlive() && !boss( attacker )
					&& Random.Float() < Gacha.luck( a, 0.20f )){
				Buff.prolong( attacker, Paralysis.class, 1f );
				say( attacker, VOID, "unseal" );
			}
		} else if (a instanceof com.shatteredpixel.shatteredpixeldungeon.items.armor.EnergySuit){
			//반사 장갑복: 25% 공격자에게 3+강화 피해를 되돌림
			if (attacker != null && attacker != defender && attacker.isAlive() && Random.Float() < Gacha.luck( a, 0.25f )){
				attacker.damage( 3 + a.buffedLvl(), a );
				say( defender, 0x9FE0FF, "reflect" );
			}
		} else if (a instanceof com.shatteredpixel.shatteredpixeldungeon.items.armor.NanoArmor){
			//나노 방벽: 20% 최대 체력 5% 보호막
			if (defender.isAlive() && Random.Float() < Gacha.luck( a, 0.20f )){
				shield( defender, Math.max( 1, Math.round( defender.HT * 0.05f ) ) );
			}
		} else if (a instanceof ClockworkArmor){
			//역행 태엽: 20% 확률로 공격자 3턴 느려짐
			if (attacker != null && attacker != defender && attacker.isAlive() && Random.Float() < Gacha.luck( a, 0.20f )){
				Buff.prolong( attacker, Slow.class, 3f );
				say( attacker, 0x8FE8D8, "rewind" );
			}
		}
		return damage;
	}

	// ───── 회피 ─────
	public static float evasion( Item a, Char owner, float evasion ){
		if (a instanceof RavenMail){
			//새벽 깃: 체력이 절반보다 많으면 회피 +25%
			if (owner != null && owner.HP * 2 > owner.HT) evasion *= 1.25f;
		}
		return evasion;
	}
}
