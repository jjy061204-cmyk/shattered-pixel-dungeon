/*
 * Pixel Dungeon
 * Copyright (C) 2012-2015 Oleg Dolya
 *
 * Shattered Pixel Dungeon
 * Copyright (C) 2014-2026 Evan Debenham
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <http://www.gnu.org/licenses/>
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.duelist.Challenge;
import com.shatteredpixel.shatteredpixeldungeon.items.trinkets.RatSkull;
import com.watabou.utils.Random;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;

public class MobSpawner extends Actor {
	{
		actPriority = BUFF_PRIO; //as if it were a buff.
	}

	@Override
	protected boolean act() {

		if (Dungeon.level.mobCount() < Dungeon.level.mobLimit()) {

			//must spawn a mob in at least a 12 tile path away, no spawn during duelist challenge either
			if (Dungeon.hero.buff(Challenge.DuelParticipant.class) == null && Dungeon.level.spawnMob(12)){
				spend(Dungeon.level.respawnCooldown());
			} else {
				//try again in 1 turn
				spend(TICK);
			}

		} else {
			spend(Dungeon.level.respawnCooldown());
		}

		return true;
	}

	public void resetCooldown(){
		spend(-cooldown());
		spend(Dungeon.level.respawnCooldown());
	}

	public static ArrayList<Class<? extends Mob>> getMobRotation(int depth ){
		depth = com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.eq( depth );   //모드: 뒤집힌 던전
		ArrayList<Class<? extends Mob>> mobs = standardMobRotation( depth );
		addRareMobs(depth, mobs);
		//모드: 고룡의 둥지 희귀 몹 (용골 망령, 2.5%)
		if (dragonNest( depth )) DragonNestMobs.addRare( mobs );
		//모드: 거대한 도서관 희귀 몹 (거니는 서가, 2.5%)
		if (library( depth )) LibraryMobs.addRare( mobs );
		swapMobAlts(mobs);
		Random.shuffle(mobs);
		return mobs;
	}

	//모드: 몬스터가 원래 처음 나오는 깊이 (희귀 변종은 원래 몬스터 기준). 없으면 0
	public static int firstDepth( Class<? extends Mob> cls ){
		Class<? extends Mob> base = cls;
		for (java.util.Map.Entry<Class<? extends Mob>, Class<? extends Mob>> e : RARE_ALTS.entrySet()){
			if (e.getValue() == cls) base = e.getKey();
		}
		for (int d = 1; d <= 26; d++){
			if (standardMobRotation( d ).contains( base )) return d;
		}
		if (base == Thief.class) return 4;
		if (base == Bat.class) return 9;
		if (base == Ghoul.class || base == VampireBride.class || base == GnollCenturion.class) return 14;
		if (base == Succubus.class) return 19;
		return 0;
	}

	private static boolean dragonNest( int depth ){
		return depth >= 21 && depth <= 25 && Dungeon.branch == 0
				&& com.shatteredpixel.shatteredpixeldungeon.levels.Routes.halls() == com.shatteredpixel.shatteredpixeldungeon.levels.Routes.Halls.DRAGON_RUINS;
	}

	private static boolean library( int depth ){
		return depth >= 21 && depth <= 25 && Dungeon.branch == 0
				&& com.shatteredpixel.shatteredpixeldungeon.levels.Routes.halls() == com.shatteredpixel.shatteredpixeldungeon.levels.Routes.Halls.GREAT_LIBRARY;
	}

	//returns a rotation of standard mobs, unshuffled.
	private static ArrayList<Class<? extends Mob>> standardMobRotation( int depth ){
		//모드: 갈림길 루트 '고룡의 둥지'의 지옥 (서큐버스→무녀, 악마의 눈→와이번, 전갈→용인 사냥꾼)
		if (dragonNest( depth )) return DragonNestMobs.rotation( depth );
		//모드: 갈림길 루트 '거대한 도서관'의 지옥 (서큐버스→잠식된 사서, 악마의 눈→살아 있는 마도서, 전갈→해골 필경사)
		if (library( depth )) return LibraryMobs.rotation( depth );
		//모드: 26~29층 깨어진 이차원은 층마다 하수도·감옥·광산·드워프 도시 몹 (균열에 물들어 강해짐, RiftEmpowered)
		if (depth >= 26 && depth <= 29) return com.shatteredpixel.shatteredpixeldungeon.actors.buffs.RiftEmpowered.rotation( depth );
		if (depth >= 26) depth = Math.min( 24, depth - 5 );
		//모드: 갈림길 루트 '놀 제국'의 광산 (박쥐→척후병, 거미→투척병, DM-200→고철 갑주 놀 자리)
		if (depth >= 11 && depth <= 15 && com.shatteredpixel.shatteredpixeldungeon.levels.GnollEmpire.active()){
			return gnollEmpireRotation( depth );
		}
		//모드: 갈림길 루트 '수정 광맥' (원작 동굴 몹 구성 그대로, 모두 수정에 잠식된 모습)
		if (depth >= 11 && depth <= 15 && CrystalVeinMobs.active()){
			return crystalVeinRotation( depth );
		}
		//모드: 갈림길 루트 '흡혈귀의 성' (브루트→구울 놀, 주술사→피의 사제, 거미→혈사 거미, DM-200→호위 기사)
		if (depth >= 11 && depth <= 15 && com.shatteredpixel.shatteredpixeldungeon.levels.VampireCastle.active()){
			return vampireCastleRotation( depth );
		}
		switch(depth){

			// Sewers
			case 1: default:
				//3x rat, 1x snake
				return new ArrayList<>(Arrays.asList(
						Rat.class, Rat.class, Rat.class,
						Snake.class));
			case 2:
				//2x rat, 1x snake, 2x gnoll
				return new ArrayList<>(Arrays.asList(Rat.class, Rat.class,
						Snake.class,
						Gnoll.class, Gnoll.class));
			case 3:
				//1x rat, 1x snake, 3x gnoll, 1x swarm, 1x crab
				return new ArrayList<>(Arrays.asList(Rat.class,
						Snake.class,
						Gnoll.class, Gnoll.class, Gnoll.class,
						Swarm.class,
						Crab.class));
			case 4: case 5:
				//1x gnoll, 1x swarm, 2x crab, 2x slime
				return new ArrayList<>(Arrays.asList(Gnoll.class,
						Swarm.class,
						Crab.class, Crab.class,
						Slime.class, Slime.class));

			// Prison
			case 6:
				//3x skeleton, 1x thief, 1x swarm
				return new ArrayList<>(Arrays.asList(Skeleton.class, Skeleton.class, Skeleton.class,
						Thief.class,
						Swarm.class));
			case 7:
				//3x skeleton, 1x thief, 1x DM-100, 1x guard
				return new ArrayList<>(Arrays.asList(Skeleton.class, Skeleton.class, Skeleton.class,
						Thief.class,
						DM100.class,
						Guard.class));
			case 8:
				//2x skeleton, 1x thief, 2x DM-100, 2x guard, 1x necromancer
				return new ArrayList<>(Arrays.asList(Skeleton.class, Skeleton.class,
						Thief.class,
						DM100.class, DM100.class,
						Guard.class, Guard.class,
						Necromancer.class));
			case 9: case 10:
				//1x skeleton, 1x thief, 2x DM-100, 2x guard, 2x necromancer
				return new ArrayList<>(Arrays.asList(Skeleton.class,
						Thief.class,
						DM100.class, DM100.class,
						Guard.class, Guard.class,
						Necromancer.class, Necromancer.class));

			// Caves
			case 11:
				//3x bat, 1x brute, 1x shaman
				return new ArrayList<>(Arrays.asList(
						Bat.class, Bat.class, Bat.class,
						Brute.class,
						Shaman.random()));
			case 12:
				//2x bat, 2x brute, 1x shaman, 1x spinner
				return new ArrayList<>(Arrays.asList(
						Bat.class, Bat.class,
						Brute.class, Brute.class,
						Shaman.random(),
						Spinner.class));
			case 13:
				//1x bat, 2x brute, 2x shaman, 2x spinner, 1x DM-200
				return new ArrayList<>(Arrays.asList(
						Bat.class,
						Brute.class, Brute.class,
						Shaman.random(), Shaman.random(),
						Spinner.class, Spinner.class,
						DM200.class));
			case 14: case 15:
				//1x bat, 1x brute, 2x shaman, 2x spinner, 2x DM-300
				return new ArrayList<>(Arrays.asList(
						Bat.class,
						Brute.class,
						Shaman.random(), Shaman.random(),
						Spinner.class, Spinner.class,
						DM200.class, DM200.class));

			// City
			case 16:
				//3x ghoul, 1x elemental, 1x warlock
				return new ArrayList<>(Arrays.asList(
						Ghoul.class, Ghoul.class, Ghoul.class,
						Elemental.random(),
						Warlock.class));
			case 17:
				//1x ghoul, 2x elemental, 1x warlock, 1x monk
				return new ArrayList<>(Arrays.asList(
						Ghoul.class,
						Elemental.random(), Elemental.random(),
						Warlock.class,
						Monk.class));
			case 18:
				//1x ghoul, 1x elemental, 2x warlock, 2x monk, 1x golem
				return new ArrayList<>(Arrays.asList(
						Ghoul.class,
						Elemental.random(),
						Warlock.class, Warlock.class,
						Monk.class, Monk.class,
						Golem.class));
			case 19: case 20:
				//1x elemental, 2x warlock, 2x monk, 3x golem
				return new ArrayList<>(Arrays.asList(
						Elemental.random(),
						Warlock.class, Warlock.class,
						Monk.class, Monk.class,
						Golem.class, Golem.class, Golem.class));

			// Halls
			case 21:
				//2x succubus, 1x evil eye
				return new ArrayList<>(Arrays.asList(
						Succubus.class, Succubus.class,
						Eye.class));
			case 22:
				//1x succubus, 1x evil eye
				return new ArrayList<>(Arrays.asList(
						Succubus.class,
						Eye.class));
			case 23:
				//1x succubus, 2x evil eye, 1x scorpio
				return new ArrayList<>(Arrays.asList(
						Succubus.class,
						Eye.class, Eye.class,
						Scorpio.class));
			case 24: case 25: case 26:
				//1x succubus, 2x evil eye, 3x scorpio
				return new ArrayList<>(Arrays.asList(
						Succubus.class,
						Eye.class, Eye.class,
						Scorpio.class, Scorpio.class, Scorpio.class));
		}

	}

	//has a chance to add a rarely spawned mobs to the rotation
	private static ArrayList<Class<? extends Mob>> gnollEmpireRotation( int depth ){
		switch (depth){
			case 11: default:
				//3x 척후병, 1x 브루트, 1x 주술사
				return new ArrayList<>(Arrays.asList(
						GnollScout.class, GnollScout.class, GnollScout.class,
						Brute.class,
						Shaman.random()));
			case 12:
				//2x 척후병, 2x 브루트, 1x 주술사, 1x 투척병
				return new ArrayList<>(Arrays.asList(
						GnollScout.class, GnollScout.class,
						Brute.class, Brute.class,
						Shaman.random(),
						GnollJavelineer.class));
			case 13:
				//1x 척후병, 2x 브루트, 2x 주술사, 2x 투척병, 1x 고철 갑주 놀
				return new ArrayList<>(Arrays.asList(
						GnollScout.class,
						Brute.class, Brute.class,
						Shaman.random(), Shaman.random(),
						GnollJavelineer.class, GnollJavelineer.class,
						ScrapGnoll.class));
			case 14: case 15:
				//1x 척후병, 1x 브루트, 2x 주술사, 2x 투척병, 2x 고철 갑주 놀
				return new ArrayList<>(Arrays.asList(
						GnollScout.class,
						Brute.class,
						Shaman.random(), Shaman.random(),
						GnollJavelineer.class, GnollJavelineer.class,
						ScrapGnoll.class, ScrapGnoll.class));
		}
	}

	private static ArrayList<Class<? extends Mob>> crystalVeinRotation( int depth ){
		switch (depth){
			case 11: default:
				return new ArrayList<>(Arrays.asList(
						CrystalVeinMobs.CrystalBat.class, CrystalVeinMobs.CrystalBat.class, CrystalVeinMobs.CrystalBat.class,
						CrystalVeinMobs.CrystalBrute.class,
						CrystalVeinMobs.randomShaman()));
			case 12:
				return new ArrayList<>(Arrays.asList(
						CrystalVeinMobs.CrystalBat.class, CrystalVeinMobs.CrystalBat.class,
						CrystalVeinMobs.CrystalBrute.class, CrystalVeinMobs.CrystalBrute.class,
						CrystalVeinMobs.randomShaman(),
						CrystalVeinMobs.CrystalSpinner.class));
			case 13:
				return new ArrayList<>(Arrays.asList(
						CrystalVeinMobs.CrystalBat.class,
						CrystalVeinMobs.CrystalBrute.class, CrystalVeinMobs.CrystalBrute.class,
						CrystalVeinMobs.randomShaman(), CrystalVeinMobs.randomShaman(),
						CrystalVeinMobs.CrystalSpinner.class, CrystalVeinMobs.CrystalSpinner.class,
						CrystalVeinMobs.CrystalDM200.class));
			case 14: case 15:
				return new ArrayList<>(Arrays.asList(
						CrystalVeinMobs.CrystalBat.class,
						CrystalVeinMobs.CrystalBrute.class,
						CrystalVeinMobs.randomShaman(), CrystalVeinMobs.randomShaman(),
						CrystalVeinMobs.CrystalSpinner.class, CrystalVeinMobs.CrystalSpinner.class,
						CrystalVeinMobs.CrystalDM200.class, CrystalVeinMobs.CrystalDM200.class));
		}
	}

	private static ArrayList<Class<? extends Mob>> vampireCastleRotation( int depth ){
		switch (depth){
			case 11: default:
				return new ArrayList<>(Arrays.asList(
						Bat.class, Bat.class, Bat.class,
						GhoulGnoll.class,
						BloodPriest.class));
			case 12:
				return new ArrayList<>(Arrays.asList(
						Bat.class, Bat.class,
						GhoulGnoll.class, GhoulGnoll.class,
						BloodPriest.class,
						BloodSpider.class));
			case 13:
				return new ArrayList<>(Arrays.asList(
						Bat.class,
						GhoulGnoll.class, GhoulGnoll.class,
						BloodPriest.class, BloodPriest.class,
						BloodSpider.class, BloodSpider.class,
						CastleKnight.class));
			case 14: case 15:
				return new ArrayList<>(Arrays.asList(
						Bat.class,
						GhoulGnoll.class,
						BloodPriest.class, BloodPriest.class,
						BloodSpider.class, BloodSpider.class,
						CastleKnight.class, CastleKnight.class));
		}
	}

	public static void addRareMobs( int depth, ArrayList<Class<?extends Mob>> rotation ){

		//모드: 흡혈귀의 성 14층의 희귀 몹은 구울 대신 흡혈귀 신부
		if (depth == 14 && com.shatteredpixel.shatteredpixeldungeon.levels.VampireCastle.active()){
			if (Random.Float() < 0.025f) rotation.add(VampireBride.class);
			return;
		}

		//모드: 놀 제국 14층의 희귀 몹은 구울 대신 놀 백부장
		if (depth == 14 && com.shatteredpixel.shatteredpixeldungeon.levels.GnollEmpire.active()){
			if (Random.Float() < 0.025f) rotation.add(GnollCenturion.class);
			return;
		}

		switch (depth){

			// Sewers
			default:
				return;
			case 4:
				if (Random.Float() < 0.025f) rotation.add(Thief.class);
				return;

			// Prison
			case 9:
				if (Random.Float() < 0.025f) rotation.add(Bat.class);
				return;

			// Caves
			case 14:
				if (Random.Float() < 0.025f) rotation.add(Ghoul.class);
				return;

			// City
			case 19:
				if (Random.Float() < 0.025f) rotation.add(Succubus.class);
				return;
		}
	}

	//switches out regular mobs for their alt versions when appropriate
	private static void swapMobAlts(ArrayList<Class<?extends Mob>> rotation) {
		float altChance = 1 / 50f * RatSkull.exoticChanceMultiplier();
		for (int i = 0; i < rotation.size(); i++) {
			if (Random.Float() < altChance) {
				Class<? extends Mob> cl = rotation.get(i);
				Class<? extends Mob> alt = RARE_ALTS.get(cl);
				if (alt != null) {
					rotation.set(i, alt);
				}
			}
		}
	}

	public static final HashMap<Class<?extends Mob>, Class<?extends Mob>> RARE_ALTS = new HashMap<>();
	static {
		RARE_ALTS.put(Rat.class,            Albino.class);
		RARE_ALTS.put(Gnoll.class,          GnollExile.class);
		RARE_ALTS.put(Crab.class,           HermitCrab.class);
		RARE_ALTS.put(Slime.class,          CausticSlime.class);

		RARE_ALTS.put(Thief.class,          Bandit.class);
		RARE_ALTS.put(Necromancer.class,    SpectralNecromancer.class);

		RARE_ALTS.put(Brute.class,          ArmoredBrute.class);
		RARE_ALTS.put(DM200.class,          DM201.class);
		RARE_ALTS.put(CrystalVeinMobs.CrystalBrute.class, CrystalVeinMobs.CrystalArmoredBrute.class);
		RARE_ALTS.put(CrystalVeinMobs.CrystalDM200.class, CrystalVeinMobs.CrystalDM201.class);

		RARE_ALTS.put(Monk.class,           Senior.class);
		//swapping to chaos elemental actually happens in Elemental.random
		RARE_ALTS.put(Elemental.class,      Elemental.ChaosElemental.class);

		RARE_ALTS.put(Scorpio.class,        Acidic.class);
	}
}
