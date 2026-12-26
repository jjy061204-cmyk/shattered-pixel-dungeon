/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 유물수집가: 장착한 유물마다 하나씩 드러나는 '고유 능력' (12-26, 사용자 요청으로 다시 짬)
 *  수치를 조금 올리거나 버프를 주는 대신, 그 유물의 이야기에서 나온 새로운 쓰임새를 하나씩 줌
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Hunger;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invulnerability;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.MagicImmune;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Roots;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.SoulShackle;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.RelicPhantoms;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Chains;
import com.shatteredpixel.shatteredpixeldungeon.effects.Effects;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.LeafParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.Heap;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.ChaliceOfBlood;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CloakOfShadows;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.EtherealChains;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.SandalsOfNature;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.TalismanOfForesight;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.UnstableSpellbook;
import com.shatteredpixel.shatteredpixeldungeon.items.scrolls.Scroll;
import com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfTransmutation;
import com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfUpgrade;
import com.shatteredpixel.shatteredpixeldungeon.items.scrolls.exotic.ScrollOfEnchantment;
import com.shatteredpixel.shatteredpixeldungeon.items.scrolls.exotic.ScrollOfMetamorphosis;
import com.shatteredpixel.shatteredpixeldungeon.levels.Level;
import com.shatteredpixel.shatteredpixeldungeon.levels.Terrain;
import com.shatteredpixel.shatteredpixeldungeon.levels.VaultLevel;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.ArrayList;

// - 대도의 팔찌 '그림자 손': 보이는 곳에 떨어진 아이템을 충전 1로 그 자리에서 손에 넣음 (grab)
// - 그림자 망토 '남겨 둔 그림자': 은신한 자리에 그림자가 남아 적의 눈을 끎. 그림자를 누르면 자리를 바꿈 (CloakOfShadows, RelicPhantoms.LeftShadow)
// - 풍요의 뿔 '만찬': 충전 3으로 상을 차림. 산 적들이 싸움을 잊고 몰려와 먹다가 배가 불러 잠듦 (HornOfPlenty, RelicPhantoms.Feast)
// - 피의 성배 '생명의 저울': 잃은 피가 성배에 고여 가득 차면 적과 체력 비율을 맞바꿈 (ChaliceOfBlood)
// - 말린 장미 '빙의': 유령이 적의 몸에 깃들어 잠시 그 몸으로 싸움 (DriedRose, RosePossession)
// - 에테르 사슬 '영혼의 족쇄': 끌려온 적이 곁의 다른 적과 이어져 피해를 나눔 (SoulShackle)
// - 자연의 신발 '뿌리길': 풀 위에서 다른 풀로 옮겨 감, 신발의 힘이 닿은 자리에 키 큰 풀이 자람 (SandalsOfNature)
// - 예지의 부적 '뒤집힌 죽음': 충전이 가득하면 죽을 만한 피해가 예지였던 것이 됨 (foreseeDeath, Char.damage)
// - 시간의 모래시계 '되감기': 몇 턴 전의 자리와 체력으로 되돌아감 (TimekeepersHourglass)
// - 불안정한 마법서 '옮겨 적기': 직접 읽은 주문서가 여백에 적혀, 책을 읽을 때 골라 읽을 수 있음 (UnstableSpellbook)
// - 연금술 도구 상자 '만물 분해': 함정·바리케이드·책장·석상·식물을 분해해 에너지로 (AlchemistsToolkit)
// - 해골 열쇠 '문에서 문으로': 눈앞의 문을 지나온 다른 문과 이음 (SkeletonKey)
public class CollectorBonus {

	//유물수집가가 저주받지 않은 그 유물을 장착하고 있는지
	public static boolean active( Hero hero, Class<? extends Artifact> cls ){
		if (hero == null || hero.heroClass != HeroClass.COLLECTOR || hero.belongings == null) return false;
		Artifact a = hero.belongings.getItem( cls );
		return a != null && a.isEquipped( hero ) && !a.cursed && hero.buff( MagicImmune.class ) == null;
	}

	//예전 저장에 남아 있을 수 있는 옛 효과 (이제 아무 일도 하지 않음)
	public static class ChainStrikeTracker extends FlavourBuff {}
	public static class ForesightDodge extends FlavourBuff {}
	public static class ToolkitDrip extends com.shatteredpixel.shatteredpixeldungeon.actors.buffs.CounterBuff {}

	//유물을 사용한 순간 (Talent.onArtifactUsed와 같은 자리에서 불림)
	public static void onUse( Hero hero, Class<? extends Artifact> cls ){
		//공명술사: 유물을 쓸 때마다 공명이 쌓임 (다른 유물을 번갈아 쓰면 더 많이)
		if (hero.subClass == HeroSubClass.CHANNELER){
			Buff.affect( hero, Talent.RelicResonance.class ).gain( hero, cls );
		}
	}

	private static String text( String key, Object... args ){
		return Messages.get( CollectorBonus.class, key, args );
	}

	// ───────────────────────── 대도의 팔찌: 그림자 손 ─────────────────────────

	//그 칸에 손을 뻗을 수 있는지 (보이는 바닥의 아이템, 상자·상점 물건은 안 됨)
	public static boolean canGrab( Hero hero, int cell ){
		if (cell < 0 || cell == hero.pos || Dungeon.level instanceof VaultLevel) return false;
		Heap heap = Dungeon.level.heaps.get( cell );
		return heap != null && heap.type == Heap.Type.HEAP && !heap.isEmpty() && Dungeon.level.heroFOV[cell];
	}

	//집었으면 true (줍는 시간은 아이템이 스스로 씀)
	public static boolean grab( Hero hero, int cell ){
		Heap heap = Dungeon.level.heaps.get( cell );
		Item item = heap.peek();
		hero.sprite.zap( cell, null );
		hero.sprite.emitter().burst( ShadowParticle.UP, 5 );
		CellEmitter.get( cell ).burst( ShadowParticle.UP, 8 );
		Sample.INSTANCE.play( Assets.Sounds.MISS, 0.7f, 0.7f );
		if (item.doPickUp( hero, cell )){
			heap.pickUp();
			GLog.i( text( "shadow_hand", item.name() ) );
			return true;
		}
		GLog.n( Messages.capitalize( Messages.get( hero, "you_cant_have", item.name() ) ) );
		if (heap.sprite != null) heap.sprite.drop();
		return false;
	}

	// ───────────────────────── 에테르 사슬: 영혼의 족쇄 ─────────────────────────

	//끌려온 적을 원래 있던 곳에서 가장 가까운 다른 적과 이음 (동료 곁에서 떼어 내 온 것). 이을 적이 없으면 그 자리에 묶음
	public static void onChainPull( Hero hero, Char enemy, int from ){
		if (!active( hero, EtherealChains.class ) || enemy == null || !enemy.isAlive() || enemy.alignment != Char.Alignment.ENEMY) return;
		Mob near = null;
		for (Mob m : Dungeon.level.mobs){
			if (m == enemy || m.alignment != Char.Alignment.ENEMY || !m.isAlive() || !Dungeon.level.heroFOV[m.pos]) continue;
			if (Dungeon.level.distance( m.pos, from ) > SoulShackle.REACH) continue;
			if (near == null || Dungeon.level.distance( m.pos, from ) < Dungeon.level.distance( near.pos, from )) near = m;
		}
		if (near == null){
			Buff.prolong( enemy, Roots.class, SoulShackle.ALONE );
			return;
		}
		SoulShackle.join( enemy, near );
		if (hero.sprite != null && hero.sprite.parent != null && enemy.sprite != null && near.sprite != null){
			hero.sprite.parent.add( new Chains( enemy.sprite.center(), near.sprite.center(), Effects.Type.ETHEREAL_CHAIN, null ) );
			Sample.INSTANCE.play( Assets.Sounds.CHAINS, 1f, 1.3f );
		}
	}

	// ───────────────────────── 자연의 신발: 뿌리길 ─────────────────────────

	public static boolean isGrass( int cell ){
		if (cell < 0 || cell >= Dungeon.level.length()) return false;
		int t = Dungeon.level.map[cell];
		return t == Terrain.GRASS || t == Terrain.HIGH_GRASS || t == Terrain.FURROWED_GRASS || Dungeon.level.plants.get( cell ) != null;
	}

	//신발의 힘이 닿은 자리: 그 칸과 둘레의 빈 땅 몇 칸에 키 큰 풀이 자람
	public static void sprout( Hero hero, int cell ){
		if (!active( hero, SandalsOfNature.class )) return;
		ArrayList<Integer> cells = new ArrayList<>();
		for (int n : PathFinder.NEIGHBOURS9){
			int c = cell + n;
			int t = Dungeon.level.map[c];
			if ((t == Terrain.EMPTY || t == Terrain.EMPTY_DECO || t == Terrain.EMBERS || t == Terrain.GRASS || t == Terrain.FURROWED_GRASS)
					&& Dungeon.level.plants.get( c ) == null && Dungeon.level.traps.get( c ) == null && Actor.findChar( c ) == null){
				cells.add( c );
			}
		}
		Random.shuffle( cells );
		for (int i = 0; i < 3 && i < cells.size(); i++){
			int c = cells.get( i );
			Level.set( c, Terrain.HIGH_GRASS );
			GameScene.updateMap( c );
			CellEmitter.get( c ).burst( LeafParticle.LEVEL_SPECIFIC, 4 );
		}
		if (!cells.isEmpty()) Dungeon.observe();
	}

	// ───────────────────────── 예지의 부적: 뒤집힌 죽음 ─────────────────────────

	//영웅이 쓰러질 만한 피해를 입기 직전 (Char.damage). 그 장면을 예지로 되돌렸으면 true
	public static boolean foreseeDeath( Char ch, Object src ){
		if (!(ch instanceof Hero) || src instanceof Hunger) return false;
		Hero hero = (Hero) ch;
		if (!active( hero, TalismanOfForesight.class )) return false;
		TalismanOfForesight t = hero.belongings.getItem( TalismanOfForesight.class );
		if (!t.spendVision()) return false;
		Buff.affect( hero, Invulnerability.class, 1f );
		GameScene.flash( 0x80FFFFFF );
		Sample.INSTANCE.play( Assets.Sounds.SCAN, 1f, 0.7f );
		Sample.INSTANCE.play( Assets.Sounds.TELEPORT, 0.8f, 0.6f );
		if (hero.sprite != null){
			hero.sprite.showStatus( CharSprite.POSITIVE, text( "foreseen" ) );
			hero.sprite.emitter().burst( Speck.factory( Speck.LIGHT ), 8 );
		}
		GLog.p( text( "foreseen_log" ) );
		hero.interrupt();
		return true;
	}

	// ───────────────────────── 피의 성배: 생명의 저울 ─────────────────────────

	//영웅이 잃은 체력이 성배에 고임 (Hero.damage)
	public static void onBloodLost( Hero hero, int amount ){
		if (amount <= 0 || !active( hero, ChaliceOfBlood.class )) return;
		ChaliceOfBlood c = hero.belongings.getItem( ChaliceOfBlood.class );
		c.catchBlood( hero, amount );
	}

	// ───────────────────────── 불안정한 마법서: 옮겨 적기 ─────────────────────────

	//주문서를 직접 읽음 (Scroll.readAnimation). 강화·변환 계열은 너무 강해 적히지 않음
	public static void onScrollRead( Hero hero, Class<? extends Scroll> cls ){
		if (!active( hero, UnstableSpellbook.class )) return;
		if (cls == ScrollOfUpgrade.class || cls == ScrollOfEnchantment.class || cls == ScrollOfTransmutation.class || cls == ScrollOfMetamorphosis.class) return;
		UnstableSpellbook book = hero.belongings.getItem( UnstableSpellbook.class );
		book.copyDown( cls );
	}

	// ───────────────────────── 그림자 망토: 남겨 둔 그림자 ─────────────────────────

	//은신한 자리에서 발을 뗀 순간 그 자리에 그림자가 일어섬. 일어섰으면 true
	public static boolean leaveShadow( Hero hero, int cell ){
		if (!active( hero, CloakOfShadows.class ) || cell < 0 || Actor.findChar( cell ) != null) return false;
		RelicPhantoms.LeftShadow.rise( hero, cell );
		return true;
	}

	// ───────────────────────── 설명 ─────────────────────────

	//유물 설명 아래에 붙는 고유 능력 문구 (유물수집가일 때만)
	public static String info( Hero hero, Item artifact ){
		if (hero == null || hero.heroClass != HeroClass.COLLECTOR) return null;
		String key = artifact.getClass().getSimpleName().toLowerCase();
		String txt = Messages.get( CollectorBonus.class, key );
		if (txt == null || txt.equals( Messages.NO_TEXT_FOUND )) return null;
		return txt;
	}
}
