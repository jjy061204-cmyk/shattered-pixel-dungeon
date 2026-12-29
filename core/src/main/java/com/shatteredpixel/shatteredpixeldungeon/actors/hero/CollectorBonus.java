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

import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.collector.RelicUnleash;
import com.shatteredpixel.shatteredpixeldungeon.effects.GuideWisp;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.GuidingLantern;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.MagicImmune;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Roots;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.SoulShackle;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Foretold;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.RelicPhantoms;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Chains;
import com.shatteredpixel.shatteredpixeldungeon.effects.Effects;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.LeafParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.Heap;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.ChaliceOfBlood;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CloakOfShadows;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.EtherealChains;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.MasterThievesArmband;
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
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.ArrayList;

// - 대도의 팔찌 '그림자 손': 보이는 곳에 떨어진 아이템을 충전 1로 그 자리에서 손에 넣음 (grab)
// - 그림자 망토 '남겨 둔 그림자': 은신한 자리에 그림자가 남아 적의 눈을 끎. 그림자를 누르면 자리를 바꿈 (CloakOfShadows, RelicPhantoms.LeftShadow)
// - 풍요의 뿔 '삼키는 뿔': 충전 2로 체력이 얼마 남지 않은 적을 통째로 삼키고 그 적에게 어울리는 음식을 내놓음 (HornOfPlenty)
// - 피의 성배 '생명의 저울': 잃은 피가 성배에 고여 가득 차면 적과 체력 비율을 맞바꿈 (ChaliceOfBlood)
// - 말린 장미 '빙의': 유령이 적의 몸에 깃들어 잠시 그 몸으로 싸움 (DriedRose, RosePossession)
// - 에테르 사슬 '영혼의 족쇄': 끌려온 적이 곁의 다른 적과 이어져 피해를 나눔 (SoulShackle)
// - 자연의 신발 '뿌리길': 풀 위에서 다른 풀로 옮겨 감, 신발의 힘이 닿은 자리에 키 큰 풀이 자람 (SandalsOfNature)
// - 예지의 부적 '한 수 앞': 보이는 적이 다음 턴에 내디딜 자리와 다음 공격의 명중 여부가 미리 보임 (foresee, Foretold, ForesightFX, Char.fate)
// - 시간의 모래시계 '멈춘 자리': 3x3 타일의 시간만 멈춤. 멈춘 동안 적이 받은 피해는 풀릴 때 한꺼번에 (TimekeepersHourglass, StoppedPlace)
// - 불안정한 마법서 '옮겨 적기': 직접 읽은 주문서가 여백에 적혀, 책을 읽을 때 골라 읽을 수 있음 (UnstableSpellbook)
// - 연금술 도구 상자 '만물 분해': 함정·바리케이드·책장·석상·식물을 분해해 에너지로 (AlchemistsToolkit)
// - 해골 열쇠 '문에서 문으로': 눈앞의 문을 지나온 다른 문과 이음 (SkeletonKey)
public class CollectorBonus {

	//유물수집가가 저주받지 않은 그 유물을 장착하고 있는지
	public static boolean active( Hero hero, Class<? extends Artifact> cls ){
		if (hero == null || hero.heroClass != HeroClass.COLLECTOR || hero.belongings == null) return false;
		Artifact a = hero.belongings.getItem( cls );
		return a != null && a.isEquipped( hero ) && !a.resting() && !a.cursed && hero.buff( MagicImmune.class ) == null;
	}

	//유물 본래의 효과에 곱하는 것: 유물 개방 동안 1.5
	public static float surge(){
		return RelicUnleash.open( Dungeon.hero ) ? 1f + RelicUnleash.POWER : 1f;
	}

	//고유 능력에 곱하는 것: 도금하면 +50%, 유물 개방 동안 +50% (1 / 1.5 / 2)
	public static float grace( Artifact a ){
		return (a != null && a.gilded() ? 1.5f : 1f) + (RelicUnleash.open( Dungeon.hero ) ? RelicUnleash.POWER : 0f);
	}

	public static float grace( Hero hero, Class<? extends Artifact> cls ){
		return grace( hero == null ? null : hero.belongings.getItem( cls ) );
	}

	//예전 저장에 남아 있을 수 있는 옛 효과 (이제 아무 일도 하지 않음)
	public static class ChainStrikeTracker extends FlavourBuff {}
	public static class ForesightDodge extends FlavourBuff {}
	public static class ToolkitDrip extends com.shatteredpixel.shatteredpixeldungeon.actors.buffs.CounterBuff {}

	//유물을 사용한 순간 (Talent.onArtifactUsed와 같은 자리에서 불림)
	public static void onUse( Hero hero, Class<? extends Artifact> cls ){
		RelicUnleash.onUse( hero );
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
			//도금·개방: 그 둘레 1/2칸에 떨어진 것까지 한꺼번에
			int reach = Math.round( 2 * (grace( hero, MasterThievesArmband.class ) - 1f) );
			if (reach > 0) for (Heap h : Dungeon.level.heaps.valueList().toArray( new Heap[0] )){
				if (h.pos == cell || Dungeon.level.distance( h.pos, cell ) > reach || !canGrab( hero, h.pos )) continue;
				Item more = h.peek();
				CellEmitter.get( h.pos ).burst( ShadowParticle.UP, 6 );
				if (more.doPickUp( hero, h.pos )){
					hero.spend( -more.pickupDelay() );   //한 번에 집은 것으로 침
					h.pickUp();
					GLog.i( text( "shadow_hand", more.name() ) );
				}
			}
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
		int many = Math.round( 3 * grace( hero, SandalsOfNature.class ) );
		for (int i = 0; i < many && i < cells.size(); i++){
			int c = cells.get( i );
			Level.set( c, Terrain.HIGH_GRASS );
			GameScene.updateMap( c );
			CellEmitter.get( c ).burst( LeafParticle.LEVEL_SPECIFIC, 4 );
		}
		if (!cells.isEmpty()) Dungeon.observe();
	}

	// ───────────────────────── 예지의 부적: 한 수 앞 ─────────────────────────

	//영웅의 차례가 시작될 때마다 (Hero.ready). 부적이 없으면 null
	public static ArrayList<Foretold> foresee( Hero hero ){
		if (!active( hero, TalismanOfForesight.class ) || !hero.isAlive()) return null;
		return Foretold.look( hero );
	}

	//도금·유물 개방: 미리 본 공격을 25%/50% 더 잘 피함 (Char.rollHit — 미리 볼 때도 같은 값을 써서 표식과 어긋나지 않음)
	public static float foresightEvasion( Hero hero ){
		return active( hero, TalismanOfForesight.class ) ? 1f + (grace( hero, TalismanOfForesight.class ) - 1f) / 2f : 1f;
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

	// ───────────────────────── 인도자의 랜턴: 길잡이 불씨 ─────────────────────────

	private static final int GUIDE_TILES = 20;

	//충전량이 탈 때마다: 불씨 하나가 아직 못 찾은 계단(찾았으면 아직 못 본 가장 가까운 아이템)까지 날아가며 안 가 본 길을 밝힘
	public static void guide( Hero hero ){
		if (!active( hero, GuidingLantern.class ) || Dungeon.level.locked || Dungeon.level instanceof VaultLevel) return;
		Level lvl = Dungeon.level;
		boolean[] way = lvl.passable.clone();
		for (int i = 0; i < way.length; i++) if (lvl.map[i] == Terrain.SECRET_DOOR) way[i] = true;
		int exit = lvl.exit();
		PathFinder.buildDistanceMap( hero.pos, way );
		int goal = -1;
		if (exit > 0 && !known( exit )){
			//계단은 지나갈 수 없는 칸일 수 있어 옆 칸까지 봄
			if (PathFinder.distance[exit] != Integer.MAX_VALUE) goal = exit;
			else for (int n : PathFinder.NEIGHBOURS8){
				int c = exit + n;
				if (c >= 0 && c < way.length && PathFinder.distance[c] != Integer.MAX_VALUE
						&& (goal == -1 || PathFinder.distance[c] < PathFinder.distance[goal])) goal = c;
			}
		}
		if (goal == -1){
			for (Heap h : lvl.heaps.valueList()){
				if (h.isEmpty() || known( h.pos ) || PathFinder.distance[h.pos] == Integer.MAX_VALUE) continue;
				if (goal == -1 || PathFinder.distance[h.pos] < PathFinder.distance[goal]) goal = h.pos;
			}
		}
		if (goal == -1 || goal == hero.pos){
			GLog.i( text( "no_guide" ) );
			return;
		}
		PathFinder.Path path = PathFinder.find( hero.pos, goal, way );
		if (path == null) return;
		ArrayList<Integer> seen = new ArrayList<>();
		int fresh = 0;
		for (int c : path){
			if (fresh >= GUIDE_TILES * grace( hero, GuidingLantern.class )) break;
			if (!known( c )) fresh++;
			seen.add( c );
			for (int n : PathFinder.NEIGHBOURS9){
				int k = c + n;
				if (k < 0 || k >= lvl.length() || !lvl.discoverable[k]) continue;
				lvl.mapped[k] = true;
				if (lvl.secret[k]){
					int old = lvl.map[k];
					lvl.discover( k );
					GameScene.discoverTile( k, old );
				}
			}
		}
		GuideWisp.fly( hero.pos, seen );
		GLog.i( text( seen.contains( goal ) ? goal == exit || lvl.adjacent( goal, exit ) ? "guide_exit" : "guide_item" : "guide" ) );
	}

	private static boolean known( int cell ){
		return Dungeon.level.visited[cell] || Dungeon.level.mapped[cell];
	}

	// ───────────────────────── 설명 ─────────────────────────

	//유물 설명 아래에 붙는 고유 능력 문구 (유물수집가일 때만)
	public static String info( Hero hero, Item artifact ){
		if (hero == null || hero.heroClass != HeroClass.COLLECTOR) return null;
		String key = artifact.getClass().getSimpleName().toLowerCase( java.util.Locale.ENGLISH );
		String txt = Messages.get( CollectorBonus.class, key );
		if (txt == null || txt.equals( Messages.NO_TEXT_FOUND )) return null;
		return txt;
	}
}
