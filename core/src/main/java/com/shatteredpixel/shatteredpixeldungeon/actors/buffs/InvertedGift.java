/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 도전 '뒤집힌 던전' 후반(감옥 9~6층·하수도 4~1층) 몬스터의 특수 능력: 종마다 하나씩 (26~29층 RiftEmpowered와 겹치지 않는 새 능력)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Blob;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.ToxicGas;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.*;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.glyphs.AntiMagic;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.HashSet;

public class InvertedGift extends Buff {

	{
		type = buffType.NEUTRAL;
		revivePersists = true;
	}

	public enum Kind {
		NONE,
		//하수도
		PACK,       //쥐: 둘러싼 쥐가 많을수록 강하게 묾
		MOLT,       //뱀: 체력이 절반이 되면 한 번 허물을 벗음
		WARCRY,     //놀: 함성으로 둘레의 적을 북돋움
		PLAGUE,     //파리 떼: 쓰러지며 독가스를 남김
		SHELL,      //게: 5턴마다 한 번 근접 공격을 막음
		STICKY,     //슬라임: 때린 쪽의 발이 가끔 달라붙음
		//감옥
		UNDYING,    //해골: 한 번 다시 일어섬
		VITALS,     //도둑: 5턴마다 급소를 찌름
		OVERLOAD,   //DM-100: 쓰러지면 잠시 뒤 터짐 (예고)
		BULWARK,    //교도관: 멀리서 온 공격·마법에 강함
		SOUL_SPLIT, //강령술사: 피해를 해골과 나눔
		SHRIEK      //박쥐: 물면서 둘레의 적을 불러 모음
	}

	public Kind kind = Kind.NONE;
	private int cd = 0;          //다음에 쓸 때까지
	private int cry = 0;         //함성의 힘이 남은 턴
	private boolean used = false;

	private static final int GAS = 30;

	private static Kind kindOf( Mob m ){
		if (m instanceof FetidRat || m instanceof GnollTrickster || m instanceof GreatCrab || m instanceof Necromancer.NecroSkeleton) return Kind.NONE;
		if (m instanceof Rat) return Kind.PACK;
		if (m instanceof Snake) return Kind.MOLT;
		if (m instanceof Gnoll) return Kind.WARCRY;
		if (m instanceof Swarm) return Kind.PLAGUE;
		if (m instanceof Crab) return Kind.SHELL;
		if (m instanceof Slime) return Kind.STICKY;
		if (m instanceof Skeleton) return Kind.UNDYING;
		if (m instanceof Thief) return Kind.VITALS;
		if (m instanceof DM100) return Kind.OVERLOAD;
		if (m instanceof Guard) return Kind.BULWARK;
		if (m instanceof Necromancer) return Kind.SOUL_SPLIT;
		if (m instanceof Bat) return Kind.SHRIEK;
		return Kind.NONE;
	}

	//몹이 층에 처음 놓일 때 (InvertedDungeon.onAdd)
	public static void grant( Mob m ){
		if (!InvertedDungeon.lateGame() || m.alignment != Char.Alignment.ENEMY) return;
		Kind k = kindOf( m );
		if (k != Kind.NONE) Buff.affect( m, InvertedGift.class ).kind = k;
	}

	private static InvertedGift of( Char ch ){
		if (ch == null || ch.alignment != Char.Alignment.ENEMY) return null;
		return ch.buff( InvertedGift.class );
	}

	private static void say( Char ch, String key ){
		if (ch.sprite != null && ch.sprite.visible) ch.sprite.showStatus( CharSprite.WARNING, Messages.get( InvertedGift.class, key ) );
	}

	// ───── 걸개 (Char.attack · Char.damage · Mob.die) ─────

	public static float meleeFactor( Char attacker, Char enemy ){
		InvertedGift g = of( attacker );
		if (g == null || enemy == null) return 1f;
		float f = g.cry > 0 ? 1.25f : 1f;
		if (g.kind == Kind.PACK){
			int n = 0;
			for (Mob m : Dungeon.level.mobs){
				if (m != attacker && m instanceof Rat && m.isAlive() && m.alignment == Char.Alignment.ENEMY
						&& Dungeon.level.adjacent( m.pos, enemy.pos )) n++;
			}
			f *= 1f + 0.2f * Math.min( 3, n );
		} else if (g.kind == Kind.VITALS && g.cd <= 0){
			g.cd = 5;
			say( attacker, "vitals" );
			f *= 1.75f;
		}
		return f;
	}

	public static void afterAttack( Char attacker, Char enemy, int dmg ){
		InvertedGift g = of( attacker );
		if (g == null || dmg <= 0 || g.kind != Kind.SHRIEK || g.cd > 0) return;
		g.cd = 6;
		for (Mob m : Dungeon.level.mobs){
			if (m != attacker && m.alignment == Char.Alignment.ENEMY && Dungeon.level.distance( m.pos, attacker.pos ) <= 10) m.beckon( enemy.pos );
		}
		say( attacker, "shriek" );
	}

	public static void onDefend( Char defender, Char attacker ){
		InvertedGift g = of( defender );
		if (g == null || g.kind != Kind.STICKY || attacker == null || !attacker.isAlive()) return;
		if (!Dungeon.level.adjacent( defender.pos, attacker.pos ) || Random.Int( 4 ) != 0 || attacker.flying) return;
		Buff.prolong( attacker, Roots.class, 2f );
	}

	public static int damageTaken( Char ch, int dmg, Object src ){
		InvertedGift g = of( ch );
		if (g == null || dmg <= 0) return dmg;
		switch (g.kind){
			case SHELL:
				if (g.cd > 0 || !(src instanceof Char)) return dmg;
				g.cd = 5;
				say( ch, "shell" );
				if (Dungeon.level.heroFOV[ch.pos]) Sample.INSTANCE.play( Assets.Sounds.HIT_PARRY, 1f, 0.9f );
				return 0;
			case UNDYING:
				if (g.used || dmg < ch.HP + ch.shielding()) return dmg;
				g.used = true;
				ch.HP = Math.max( 1, Math.round( ch.HT * 0.3f ) );
				say( ch, "undying" );
				if (Dungeon.level.heroFOV[ch.pos]){
					CellEmitter.get( ch.pos ).burst( Speck.factory( Speck.BONE ), 8 );
					Sample.INSTANCE.play( Assets.Sounds.BONES );
				}
				return 0;
			case BULWARK:
				if ((src instanceof Char && !Dungeon.level.adjacent( ch.pos, ((Char) src).pos )) || AntiMagic.RESISTS.contains( src.getClass() )){
					return (int) Math.ceil( dmg * 0.6f );
				}
				return dmg;
			case SOUL_SPLIT: {
				if (src instanceof InvertedGift) return dmg;
				Mob best = null;
				for (Mob m : Dungeon.level.mobs){
					if (m instanceof Skeleton && m.isAlive() && m.alignment == Char.Alignment.ENEMY && Dungeon.level.distance( m.pos, ch.pos ) <= 6
							&& (best == null || Dungeon.level.distance( m.pos, ch.pos ) < Dungeon.level.distance( best.pos, ch.pos ))) best = m;
				}
				if (best == null) return dmg;
				int share = dmg / 2;
				if (share > 0){
					best.damage( share, g );
					if (best.sprite != null && best.sprite.visible) best.sprite.emitter().burst( ShadowParticle.UP, 4 );
				}
				return dmg - share;
			}
			default:
				return dmg;
		}
	}

	public static void onDie( Mob m ){
		InvertedGift g = of( m );
		if (g == null || Dungeon.hero == null || !Dungeon.hero.isAlive()) return;
		if (g.kind == Kind.PLAGUE){
			GameScene.add( Blob.seed( m.pos, GAS, ToxicGas.class ) );
		} else if (g.kind == Kind.OVERLOAD){
			HashSet<Integer> cells = new HashSet<>();
			for (int n : PathFinder.NEIGHBOURS9){
				if (!Dungeon.level.solid[m.pos + n]) cells.add( m.pos + n );
			}
			InvertedStrike.aim( Dungeon.hero, InvertedStrike.Kind.SPARK, cells, 14, 24, 0, DM100.class );
			say( m, "overload" );
		}
	}

	// ───── 매 턴 ─────

	@Override
	public boolean act(){
		if (cd > 0) cd--;
		if (cry > 0) cry--;
		if (target instanceof Mob && target.isAlive() && target.alignment == Char.Alignment.ENEMY){
			Mob m = (Mob) target;
			if (kind == Kind.WARCRY && cd <= 0 && m.state == m.HUNTING && m.fieldOfView != null
					&& m.fieldOfView.length == Dungeon.level.length() && m.fieldOfView[Dungeon.hero.pos] && Dungeon.hero.invisible <= 0){
				cd = 15;
				for (Mob o : Dungeon.level.mobs){
					InvertedGift g = of( o );
					if (g != null && Dungeon.level.distance( o.pos, m.pos ) <= 5) g.cry = 6;
				}
				say( m, "warcry" );
				if (m.sprite != null && m.sprite.visible){
					m.sprite.centerEmitter().start( Speck.factory( Speck.SCREAM ), 0.3f, 2 );
					Sample.INSTANCE.play( Assets.Sounds.CHALLENGE, 0.6f, 1.3f );
				}
			} else if (kind == Kind.MOLT && !used && m.HP * 2 <= m.HT){
				used = true;
				int heal = Math.round( m.HT * 0.25f );
				m.HP = Math.min( m.HT, m.HP + heal );
				for (Buff b : m.buffs()) if (b.type == buffType.NEGATIVE) b.detach();
				Buff.prolong( m, Haste.class, 4f );
				say( m, "molt" );
				if (m.sprite != null && m.sprite.visible){
					m.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( heal ), FloatingText.HEALING );
					CellEmitter.get( m.pos ).burst( Speck.factory( Speck.WOOL ), 4 );
				}
			}
		}
		spend( TICK );
		return true;
	}

	// ───── 표시 ─────

	@Override
	public int icon(){
		return kind == Kind.NONE ? BuffIndicator.NONE : BuffIndicator.UPGRADE;
	}

	@Override
	public void tintIcon( Image icon ){
		icon.hardlight( cry > 0 ? 0xFF7040 : 0x9068D8 );
	}

	@Override
	public String desc(){
		String k = kind.name().toLowerCase( java.util.Locale.ENGLISH );
		String s = Messages.get( this, "desc" ) + "\n\n_" + Messages.get( this, "k_" + k ) + "_: " + Messages.get( this, "d_" + k );
		if (cry > 0) s += "\n\n" + Messages.get( this, "cry", cry );
		return s;
	}

	private static final String KIND = "kind", CD = "cd", CRY = "cry", USED = "used";

	@Override
	public void storeInBundle( Bundle bundle ){
		super.storeInBundle( bundle );
		bundle.put( KIND, kind );
		bundle.put( CD, cd );
		bundle.put( CRY, cry );
		bundle.put( USED, used );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ){
		super.restoreFromBundle( bundle );
		kind = bundle.getEnum( KIND, Kind.class );
		cd = bundle.getInt( CD );
		cry = bundle.getInt( CRY );
		used = bundle.getBoolean( USED );
	}
}
