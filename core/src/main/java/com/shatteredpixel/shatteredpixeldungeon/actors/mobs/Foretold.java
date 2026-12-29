/*
 * Mirror Pixel Dungeon — 유물수집가의 예지의 부적 '한 수 앞' (사용자가 고름, 12-26).
 *
 * 영웅이 지금 자리에서 한 턴을 보냈을 때 보이는 적들이 할 일을 미리 셈.
 *  - 내디딜 칸: 몹의 길 찾기(Mob.nextStep)를 그대로 쓰되 자리·길·시야를 잠깐 바꿨다가 모두 되돌림
 *  - 돌아다니던 적이 이번 턴에 영웅을 알아챌지도 그 운을 미리 정해 두고 셈함 (Mob.omen)
 *  - 영웅을 때릴 적: 그 공격의 운을 미리 정해 두고(Char.fate) 맞을지 빗나갈지 재어 봄. 그 적이 실제로 때릴 때 같은 운을 씀
 * 몬스터의 특별한 기술과 보스의 움직임은 내다보지 않음.
 */
package com.shatteredpixel.shatteredpixeldungeon.actors.mobs;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vertigo;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.watabou.noosa.Game;
import com.watabou.utils.BArray;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.ArrayList;

public class Foretold {

	public static final int NONE = 0, HIT = 1, MISS = 2;

	public final Mob mob;
	public int cell = -1;       //다음 턴이 끝났을 때 서 있을 칸 (-1이면 움직이지 않음)
	public int blow = NONE;     //영웅을 때린다면 그 결과

	//셈하는 동안만 씀: 되돌릴 것과 이 적의 다음 행동 때
	private final int homePos;
	private final PathFinder.Path homePath;
	private final boolean[] homeView;
	private final Mob.AiState homeState;
	private float at;

	private Foretold( Mob m ){
		mob = m;
		homePos = m.pos;
		homePath = m.route();
		homeView = m.fieldOfView;
		homeState = m.state;
		at = Math.max( 0, m.cooldown() );
	}

	private void restore(){
		mob.pos = homePos;
		mob.route( homePath );
		mob.fieldOfView = homeView;
		mob.state = homeState;
	}

	public static ArrayList<Foretold> look( Hero hero ){
		ArrayList<Foretold> all = new ArrayList<>();
		for (Actor a : Actor.inOrder()){
			if (!(a instanceof Mob)) continue;
			Mob m = (Mob) a;
			if (m.alignment != Char.Alignment.ENEMY || !m.isAlive() || m.sprite == null || m.paralysed > 0
					|| m.state == m.PASSIVE || m.state == m.SLEEPING || Dungeon.level.distance( m.pos, hero.pos ) > 12) continue;
			all.add( new Foretold( m ) );
		}
		if (all.isEmpty()) return all;

		try {
			//한 턴 안에서 일어날 일을 때 순서대로 (빠른 적은 여러 번 움직임)
			for (int guard = 0; guard < 200; guard++){
				Foretold next = null;
				for (Foretold f : all) if (f.at < 0.999f && (next == null || f.at < next.at)) next = f;
				if (next == null) break;
				next.think( hero );
			}
		} catch (Exception e){
			//미리 보기가 잘못되어도 게임은 그대로 이어짐
			Game.reportException( e );
			for (Foretold f : all) { f.cell = -1; f.blow = NONE; }
		} finally {
			for (Foretold f : all) f.restore();
		}

		ArrayList<Foretold> seen = new ArrayList<>();
		for (Foretold f : all){
			//보이지 않는 적은 다른 적의 길을 막는지만 셈하고 보여 주지 않음
			if (!Dungeon.level.heroFOV[f.homePos]) continue;
			if (f.cell == f.homePos) f.cell = -1;
			if (f.cell != -1 || f.blow != NONE) seen.add( f );
		}
		return seen;
	}

	private void think( Hero hero ){
		//거대한 도서관의 몹: 소리를 듣거나 서가를 드나드는 움직임은 미리 알 수 없음
		if (mob instanceof LibraryMobs.Erratic){
			at = Float.MAX_VALUE;
			return;
		}
		mob.fieldOfView = new boolean[Dungeon.level.length()];
		Dungeon.level.updateFieldOfView( mob, mob.fieldOfView );

		Char foe = mob.enemy;
		if (foe == null || !foe.isAlive()) foe = mob.state == mob.FLEEING ? null : hero;
		boolean inView = foe != null && mob.fieldOfView[foe.pos] && foe.invisible <= 0;

		//이번 턴에 영웅을 알아챌지 (알아채면 같은 턴에 곧바로 쫓기 시작함)
		if (mob.state instanceof Mob.Wandering && inView && Dungeon.level.heroFOV[homePos] && cell == -1){
			if (mob.omen < 0) mob.omen = Random.Float();
			if (mob.omen < ((Mob.Wandering) mob.state).detectionChance( foe )) mob.state = mob.HUNTING;
		}

		if (mob.state == mob.HUNTING && inView && !mob.isCharmedBy( foe ) && mob.canAttack( foe )){
			if (foe == hero && Dungeon.level.heroFOV[homePos] && !telegraphs()) blow = !warded( hero ) && Char.foreseeHit( mob, hero, accuracy( hero ) ) ? HIT : MISS;
			at = Float.MAX_VALUE;
			return;
		}

		int goal = inView && mob.state != mob.WANDERING ? foe.pos : mob.target;
		int step = goal == -1 ? -1 : step( goal, inView );
		if (step == -1){
			at = Float.MAX_VALUE;
			return;
		}
		mob.pos = cell = step;
		at += 1f / mob.speed();
	}

	//인도자의 랜턴에 막힐 마법인지 (떨어져서 쏠 때만)
	private boolean warded( Hero hero ){
		return !Dungeon.level.adjacent( mob.pos, hero.pos ) && com.shatteredpixel.shatteredpixeldungeon.items.artifacts.GuidingLantern.wards( mob, hero );
	}

	//때리기 전에 스스로 예고하는 적은 표식을 붙이지 않음
	private boolean telegraphs(){
		return mob instanceof Eye || mob instanceof DragonNestMobs.Wyvern
				|| (mob instanceof Elemental && Char.hasProp( mob, Char.Property.MINIBOSS ));
	}

	//떨어져서 마법을 쏘는 적은 정확성이 두 배 (Char.hit의 magic)
	private float accuracy( Hero hero ){
		boolean caster = mob instanceof Shaman || mob instanceof DM100 || mob instanceof Warlock || mob instanceof Elemental
				|| mob instanceof CrystalWisp || mob instanceof RuneSentinel;
		return caster && !Dungeon.level.adjacent( mob.pos, hero.pos ) ? 2f : 1f;
	}

	private int step( int goal, boolean inView ){
		if (mob.rooted || goal == mob.pos || mob.buff( Vertigo.class ) != null
				|| Char.hasProp( mob, Char.Property.BOSS ) || Char.hasProp( mob, Char.Property.IMMOVABLE )) return -1;

		if (mob.state == mob.FLEEING) return away( goal );
		if (mob.state == mob.HUNTING){
			//거리를 벌리며 쏘는 적
			if (mob instanceof Scorpio && InvertedDungeon.mild( mob )){
				return inView && Dungeon.level.distance( mob.pos, goal ) > 4 ? closer( goal ) : -1;
			}
			//왕도의 쇠뇌 기사는 사거리 안이면 그 자리에서 겨눔
			if (mob instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.RoyalCrossbow && inView && Dungeon.level.distance( mob.pos, goal ) <= 7) return -1;
			if (mob instanceof LibraryMobs.Scribe) return closer( goal );   //필경사는 물러나지 않음
			if (mob instanceof GnollTrickster || mob instanceof Scorpio || mob instanceof DragonNestMobs.DragonkinHunter) return inView ? away( goal ) : -1;
			//순간이동할 자리는 아직 정해지지 않음
			if (mob instanceof Succubus && ((Succubus) mob).aboutToBlink( goal )) return -1;
		}
		if (mob instanceof GreatCrab && ((GreatCrab) mob).resting()) return -1;
		if (mob instanceof Piranha) return Dungeon.findStep( mob, goal, BArray.and( Dungeon.level.water, Dungeon.level.passable, null ), mob.fieldOfView, true );
		return closer( goal );
	}

	private int closer( int goal ){
		//길은 걸으면서 닳으므로 베껴서 씀
		PathFinder.Path copy = null;
		if (mob.route() != null){
			copy = new PathFinder.Path();
			copy.addAll( mob.route() );
		}
		mob.route( copy );
		return mob.nextStep( goal );
	}

	private int away( int goal ){
		return Dungeon.flee( mob, goal, Dungeon.level.passable, mob.fieldOfView, true );
	}
}
