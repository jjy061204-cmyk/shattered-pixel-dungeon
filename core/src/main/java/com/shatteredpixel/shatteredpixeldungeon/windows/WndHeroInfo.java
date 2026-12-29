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

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Badges;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroClass;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.IconButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.Icons;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.ScrollPane;
import com.shatteredpixel.shatteredpixeldungeon.ui.TalentButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.TalentsPane;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.noosa.ui.Component;
import com.watabou.utils.DeviceCompat;

import java.util.ArrayList;
import java.util.LinkedHashMap;

public class WndHeroInfo extends WndTabbed {

	private HeroInfoTab heroInfo;
	private TalentInfoTab talentInfo;
	private SubclassInfoTab subclassInfo;
	private ArmorAbilityInfoTab abilityInfo;

	private static int WIDTH = 120;
	private static int MIN_HEIGHT = 125;
	private static int MARGIN = 2;

	public WndHeroInfo( HeroClass cl ){

		Image tabIcon;
		switch (cl){
			case WARRIOR: default:
				tabIcon = new ItemSprite(cl == HeroClass.WARRIOR && com.shatteredpixel.shatteredpixeldungeon.AnotherMode.drawAnother(cl)
						? ItemSpriteSheet.COMPLETE_SEAL : ItemSpriteSheet.SEAL, null);
				break;
			case MAGE:
				tabIcon = new ItemSprite(com.shatteredpixel.shatteredpixeldungeon.AnotherMode.drawAnother(cl)
						? ItemSpriteSheet.ARCANE_TOME : ItemSpriteSheet.MAGES_STAFF, null);
				break;
			case ROGUE:
				tabIcon = new ItemSprite(ItemSpriteSheet.ARTIFACT_CLOAK, null);
				break;
			case HUNTRESS:
				tabIcon = new ItemSprite(ItemSpriteSheet.SPIRIT_BOW, null);
				break;
			case DUELIST:
				tabIcon = new ItemSprite(ItemSpriteSheet.RAPIER, null);
				break;
			case CLERIC:
				tabIcon = new ItemSprite(ItemSpriteSheet.ARTIFACT_TOME, null);
				break;
			case COLLECTOR:
				tabIcon = new ItemSprite(ItemSpriteSheet.ARTIFACT_ARMBAND, null);
				break;
			case VAMPIRE:
				tabIcon = new ItemSprite(ItemSpriteSheet.CRIMSON_GRAIL, null);
				break;
			case ELEMENTALIST:
				tabIcon = new ItemSprite(ItemSpriteSheet.FOREST_WAND, null);
				break;
			case MAGIC_KNIGHT:
				tabIcon = new ItemSprite(ItemSpriteSheet.ETHER_CLAY, null);
				break;
			case TAMER:
				tabIcon = new ItemSprite(com.shatteredpixel.shatteredpixeldungeon.AnotherMode.drawAnother(cl)
						? ItemSpriteSheet.SUMMON_TOME : ItemSpriteSheet.TAMING_CAPSULE, null);
				break;
			case GAMBLER:
				tabIcon = new ItemSprite(ItemSpriteSheet.GAMBLER_DECK, null);
				break;
		}

		int finalHeight = MIN_HEIGHT;

		heroInfo = new HeroInfoTab(cl);
		heroInfo.setSize(WIDTH, MIN_HEIGHT);
		//모드: 설명이 화면보다 길면 스크롤 (영웅 설명이 긴 모드 영웅들 — 창이 화면 밖으로 넘치던 문제)
		final int maxH = Math.max( MIN_HEIGHT, (int) PixelScene.uiCamera.height - 60 );
		final Component heroView;
		if (heroInfo.height() > maxH){
			heroInfo.setSize( WIDTH - 4, MIN_HEIGHT );   //오른쪽 스크롤 막대 자리
			ScrollPane sp = new ScrollPane( heroInfo );
			add( sp );
			sp.setRect( 0, 0, WIDTH, maxH );
			heroScroll = sp;
			heroView = sp;
			finalHeight = (int)Math.max(finalHeight, maxH);
		} else {
			add(heroInfo);
			heroView = heroInfo;
			finalHeight = (int)Math.max(finalHeight, heroInfo.height());
		}

		add( new IconTab( tabIcon ){
			@Override
			protected void select(boolean value) {
				super.select(value);
				heroView.visible = heroView.active = value;
			}
		});

		talentInfo = new TalentInfoTab(cl);
		add(talentInfo);
		talentInfo.setSize(WIDTH, MIN_HEIGHT);
		finalHeight = (int)Math.max(finalHeight, talentInfo.height());

		add( new IconTab( Icons.get(Icons.TALENT) ){
			@Override
			protected void select(boolean value) {
				super.select(value);
				talentInfo.visible = talentInfo.active = value;
			}
		});

		if (Badges.isUnlocked(Badges.Badge.BOSS_SLAIN_2) || DeviceCompat.isDebug()) {
			subclassInfo = new SubclassInfoTab(cl);
			subclassInfo.setSize(WIDTH, MIN_HEIGHT);
			//모드: 전직이 여섯인 마도사는 길어서 넘치면 스크롤
			final Component subView;
			if (subclassInfo.height() > maxH){
				subclassInfo.setSize( WIDTH - 4, MIN_HEIGHT );
				//스크롤 칸이 누름을 먼저 가져가므로, 누른 자리의 정보 단추를 찾아 대신 누름 (안 그러면 i가 눌리지 않음)
				subScroll = new ScrollPane( subclassInfo ){
					@Override
					public void onClick( float x, float y ){
						subclassInfo.press( x, y );
					}
				};
				add( subScroll );
				subScroll.setRect( 0, 0, WIDTH, maxH );
				subView = subScroll;
				finalHeight = (int)Math.max(finalHeight, maxH);
			} else {
				add(subclassInfo);
				subView = subclassInfo;
				finalHeight = (int)Math.max(finalHeight, subclassInfo.height());
			}

			//모드: 마도사의 세부 직업은 가면이 아니라 마법서로 정해짐
			add(new IconTab(new ItemSprite(cl == HeroClass.MAGE && com.shatteredpixel.shatteredpixeldungeon.AnotherMode.drawAnother(cl)
					? ItemSpriteSheet.SCHOOL_GRIMOIRE : ItemSpriteSheet.MASK, null)) {
				@Override
				protected void select(boolean value) {
					super.select(value);
					subView.visible = subView.active = value;
				}
			});
		}

		if (Badges.isUnlocked(Badges.Badge.BOSS_SLAIN_4) || DeviceCompat.isDebug()) {
			abilityInfo = new ArmorAbilityInfoTab(cl);
			add(abilityInfo);
			abilityInfo.setSize(WIDTH, MIN_HEIGHT);
			finalHeight = (int)Math.max(finalHeight, abilityInfo.height());

			add(new IconTab(new ItemSprite(ItemSpriteSheet.CROWN, null)) {
				@Override
				protected void select(boolean value) {
					super.select(value);
					abilityInfo.visible = abilityInfo.active = value;
				}
			});
		}

		resize(WIDTH, finalHeight);

		layoutTabs();
		talentInfo.layout();
		//모드: 창 크기가 정해진 뒤 스크롤 칸의 화면 위치를 다시 맞춤 (글이 오른쪽 아래로 밀려 잘리던 문제)
		placeHeroScroll();

		select(0);

	}

	private ScrollPane heroScroll, subScroll;

	private void placeHeroScroll(){
		if (heroScroll != null) heroScroll.setRect( heroScroll.left(), heroScroll.top(), heroScroll.width(), heroScroll.height() );
		if (subScroll != null) subScroll.setRect( subScroll.left(), subScroll.top(), subScroll.width(), subScroll.height() );
	}

	@Override
	public void offset(int xOffset, int yOffset) {
		super.offset(xOffset, yOffset);
		placeHeroScroll();
		talentInfo.layout();
	}

	private static class HeroInfoTab extends Component {

		private RenderedTextBlock title;
		private RenderedTextBlock[] info;
		private Image[] icons;

		public HeroInfoTab(HeroClass cls){
			super();
			//모드: 어나더 캐릭터를 골랐으면 어나더의 이름·설명 (마스터)
			boolean another = com.shatteredpixel.shatteredpixeldungeon.AnotherMode.supported( cls )
					&& com.shatteredpixel.shatteredpixeldungeon.AnotherMode.drawAnother( cls );
			title = PixelScene.renderTextBlock(Messages.titleCase(another
					? com.shatteredpixel.shatteredpixeldungeon.AnotherMode.title( cls ) : cls.title()), 9);
			title.hardlight(TITLE_COLOR);
			add(title);

			String[] desc_entries = (another ? com.shatteredpixel.shatteredpixeldungeon.AnotherMode.desc( cls ) : cls.desc()).split("\n\n");

			info = new RenderedTextBlock[desc_entries.length];

			for (int i = 0; i < desc_entries.length; i++){
				info[i] = PixelScene.renderTextBlock(desc_entries[i], 6);
				add(info[i]);
			}

			switch (cls){
				case VAMPIRE:
					icons = new Image[]{ new ItemSprite(ItemSpriteSheet.CRIMSON_GRAIL),
							Icons.TALENT.get(),
							new ItemSprite(ItemSpriteSheet.ORNAMENTAL_SWORD),
							new ItemSprite(ItemSpriteSheet.POTION_CRIMSON)};
					break;
				case MAGIC_KNIGHT:
					icons = new Image[]{ new ItemSprite(ItemSpriteSheet.ETHER_CLAY),
							new ItemSprite(ItemSpriteSheet.LONGSWORD),
							Icons.TALENT.get(),
							new ItemSprite(ItemSpriteSheet.SCROLL_ISAZ)};
					break;
				case TAMER:
					if (another){
						//소환사: 이차원 소환서 · 소환수 · 승급(시공의 결정) · 주문서 바치기 · 약한 몸 · 시작 장비 · 감정
						icons = new Image[]{ new ItemSprite(ItemSpriteSheet.SUMMON_TOME),
								new ItemSprite(ItemSpriteSheet.SUMMON_SCROLL),
								new ItemSprite(ItemSpriteSheet.TIME_CRYSTAL + 2),
								new ItemSprite(ItemSpriteSheet.SCROLL_GYFU),
								new ItemSprite(ItemSpriteSheet.ARMOR_CLOTH),
								new ItemSprite(ItemSpriteSheet.CONTRACT_SEAL),
								new ItemSprite(ItemSpriteSheet.SCROLL_ISAZ)};
						break;
					}
					icons = new Image[]{ new ItemSprite(ItemSpriteSheet.TAMING_CAPSULE),
							Icons.TALENT.get(),
							new ItemSprite(ItemSpriteSheet.GLOVES),
							new ItemSprite(ItemSpriteSheet.SCROLL_ISAZ)};
					break;
				case GAMBLER:
					if (another){
						icons = new Image[]{ new ItemSprite(ItemSpriteSheet.GEAR_CASE_M),
								new ItemSprite(ItemSpriteSheet.HOUSE_OF_FORTUNE),
								new ItemSprite(ItemSpriteSheet.BROKEN_DECK),
								Icons.TALENT.get(),
								new ItemSprite(ItemSpriteSheet.SCROLL_ISAZ)};
						break;
					}
					icons = new Image[]{ new ItemSprite(ItemSpriteSheet.GAMBLER_DECK),
							new ItemSprite(ItemSpriteSheet.TAROT_CARD),
							Icons.TALENT.get(),
							new ItemSprite(ItemSpriteSheet.TRUMP_DECK),
							new ItemSprite(ItemSpriteSheet.SCROLL_ISAZ)};
					break;
				case ELEMENTALIST:
					icons = new Image[]{ new ItemSprite(ItemSpriteSheet.FOREST_WAND),
							Icons.GRASS.get(),
							new ItemSprite(ItemSpriteSheet.EMBER),
							new ItemSprite(ItemSpriteSheet.SCROLL_ISAZ)};
					break;
				case COLLECTOR:
					icons = new Image[]{ new ItemSprite(ItemSpriteSheet.ARTIFACT_ARMBAND),
							new ItemSprite(ItemSpriteSheet.LIQUID_GOLD),
							Icons.TALENT.get(),
							new ItemSprite(ItemSpriteSheet.DAGGER),
							new ItemSprite(ItemSpriteSheet.SCROLL_ISAZ)};
					break;
				case WARRIOR: default:
					if (another){
						//기사단장: 완전한 인장 · 자세 · 튕기기와 기세 · 검술 · 시작 장비 · 감정
						icons = new Image[]{ new ItemSprite(ItemSpriteSheet.COMPLETE_SEAL),
								new com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon(com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon.STANCE_ATTACK),
								new com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon(com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon.STANCE_GUARD),
								new com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon(com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon.SOUTH_SWIFT),
								new ItemSprite(ItemSpriteSheet.WORN_SHORTSWORD),
								new ItemSprite(ItemSpriteSheet.SCROLL_ISAZ)};
						break;
					}
					icons = new Image[]{ new ItemSprite(ItemSpriteSheet.SEAL),
							new ItemSprite(ItemSpriteSheet.WORN_SHORTSWORD),
							new ItemSprite(ItemSpriteSheet.SCROLL_ISAZ)};
					break;
				case MAGE:
					if (another){
						//마도사: 마도서 · 무색 마법 · 마나 · 학파 · 막대 · 감정
						icons = new Image[]{ new ItemSprite(ItemSpriteSheet.ARCANE_TOME),
								com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell.MISSILE.icon( false ),
								new com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon(com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon.MANA_RELEASE),
								new ItemSprite(ItemSpriteSheet.SCHOOL_GRIMOIRE),
								new ItemSprite(ItemSpriteSheet.SCROLL_ISAZ)};
						break;
					}
					icons = new Image[]{ new ItemSprite(ItemSpriteSheet.MAGES_STAFF),
							new ItemSprite(ItemSpriteSheet.WAND_MAGIC_MISSILE),
							new ItemSprite(ItemSpriteSheet.SCROLL_ISAZ)};
					break;
				case ROGUE:
					icons = new Image[]{ new ItemSprite(ItemSpriteSheet.ARTIFACT_CLOAK),
							Icons.get(Icons.STAIRS),
							new ItemSprite(ItemSpriteSheet.DAGGER),
							new ItemSprite(ItemSpriteSheet.SCROLL_ISAZ)};
					break;
				case HUNTRESS:
					icons = new Image[]{ new ItemSprite(ItemSpriteSheet.SPIRIT_BOW),
							Icons.GRASS.get(),
							new ItemSprite(ItemSpriteSheet.GLOVES),
							new ItemSprite(ItemSpriteSheet.SCROLL_ISAZ)};
					break;
				case DUELIST:
					icons = new Image[]{ new ItemSprite(ItemSpriteSheet.RAPIER),
							new ItemSprite(ItemSpriteSheet.WAR_HAMMER),
							new ItemSprite(ItemSpriteSheet.THROWING_SPIKE),
							new ItemSprite(ItemSpriteSheet.SCROLL_ISAZ)};
					break;
				case CLERIC:
					icons = new Image[]{ new ItemSprite(ItemSpriteSheet.ARTIFACT_TOME),
							Icons.TALENT.get(),
							new ItemSprite(ItemSpriteSheet.CUDGEL),
							new ItemSprite(ItemSpriteSheet.SCROLL_ISAZ)};
					break;
			}
			for (int i = 0; i < icons.length; i++) {
				add(icons[i]);
				//모드: 문단보다 아이콘이 많으면 남는 아이콘은 숨김
				if (i >= info.length) icons[i].visible = false;
			}

		}

		@Override
		protected void layout() {
			super.layout();

			title.setPos((width-title.width())/2, MARGIN);

			float pos = title.bottom()+4*MARGIN;

			for (int i = 0; i < info.length; i++){
				info[i].maxWidth((int)width - 20);
				info[i].setPos(20, pos);

				//모드: 설명 문단 수와 아이콘 수가 달라도 튕기지 않게 함
				if (i < icons.length) {
					icons[i].x = (20-icons[i].width())/2;
					icons[i].y = info[i].top() + (info[i].height() - icons[i].height())/2;
					PixelScene.align(icons[i]);
				}

				pos = info[i].bottom() + 4*MARGIN;
			}

			height = Math.max(height, pos - 4*MARGIN);

		}
	}

	private static class TalentInfoTab extends Component {

		private RenderedTextBlock title;
		private RenderedTextBlock message;
		private TalentsPane talentPane;

		public TalentInfoTab( HeroClass cls ){
			super();
			title = PixelScene.renderTextBlock(Messages.titleCase(Messages.get(WndHeroInfo.class, "talents")), 9);
			title.hardlight(TITLE_COLOR);
			add(title);

			message = PixelScene.renderTextBlock(Messages.get(WndHeroInfo.class, "talents_msg"), 6);
			add(message);

			ArrayList<LinkedHashMap<Talent, Integer>> talents = new ArrayList<>();
			Talent.initClassTalents(cls, talents);
			talents.get(2).clear(); //we show T3 talents with subclasses

			talentPane = new TalentsPane(TalentButton.Mode.INFO, talents);
			add(talentPane);
		}

		@Override
		protected void layout() {
			super.layout();

			title.setPos((width-title.width())/2, MARGIN);
			message.maxWidth((int)width);
			message.setPos(0, title.bottom()+4*MARGIN);

			talentPane.setRect(0, message.bottom() + 3*MARGIN, width, 85);

			height = Math.max(height, talentPane.bottom());
		}
	}

	private static class SubclassInfoTab extends Component {

		private RenderedTextBlock title;
		private RenderedTextBlock message;
		private RenderedTextBlock[] subClsDescs;
		private IconButton[] subClsInfos;
		private final HeroClass cls;
		private final HeroSubClass[] subs;

		//스크롤 칸 안에서 누른 자리
		public void press( float x, float y ){
			for (int i = 0; i < subClsInfos.length; i++){
				if (!subClsInfos[i].inside( x, y )) continue;
				Sample.INSTANCE.play( Assets.Sounds.CLICK );
				Game.scene().addToFront( new WndInfoSubclass( cls, subs[i] ) );
				return;
			}
		}

		public SubclassInfoTab( HeroClass cls ){
			super();
			this.cls = cls;
			title = PixelScene.renderTextBlock(Messages.titleCase(Messages.get(WndHeroInfo.class, "subclasses")), 9);
			title.hardlight(TITLE_COLOR);
			add(title);

			message = PixelScene.renderTextBlock(Messages.get(WndHeroInfo.class, "subclasses_msg"), 6);
			add(message);

			//모드: 특수 전직은 조건과 함께 맨 아래에 (12-29)
			HeroSubClass secret = !com.shatteredpixel.shatteredpixeldungeon.AnotherMode.drawAnother( cls ) ? null
					: cls == HeroClass.WARRIOR ? HeroSubClass.SWORD_SAINT : cls == HeroClass.MAGE ? HeroSubClass.GRAND_MAGE : null;
			HeroSubClass[] all = cls.subClasses();
			if (secret != null){
				all = java.util.Arrays.copyOf( all, all.length + 1 );
				all[all.length - 1] = secret;
			}
			HeroSubClass[] subClasses = subs = all;

			subClsDescs = new RenderedTextBlock[subClasses.length];
			subClsInfos = new IconButton[subClasses.length];

			for (int i = 0; i < subClasses.length; i++){
				subClsDescs[i] = PixelScene.renderTextBlock(subClasses[i].shortDesc() + (subClasses[i].special() ? " " + Messages.get( com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Awakening.class, "condition" ) : ""), 6);
				int finalI = i;
				subClsInfos[i] = new IconButton( Icons.get(Icons.INFO) ){
					@Override
					protected void onClick() {
						Game.scene().addToFront(new WndInfoSubclass(cls, subClasses[finalI]));
					}
				};
				add(subClsDescs[i]);
				add(subClsInfos[i]);
			}

		}

		@Override
		protected void layout() {
			super.layout();

			title.setPos((width-title.width())/2, MARGIN);
			message.maxWidth((int)width);
			message.setPos(0, title.bottom()+4*MARGIN);

			float pos = message.bottom()+4*MARGIN;

			for (int i = 0; i < subClsDescs.length; i++){
				subClsDescs[i].maxWidth((int)width - 20);
				subClsDescs[i].setPos(0, pos);

				subClsInfos[i].setRect(width-20, subClsDescs[i].top() + (subClsDescs[i].height()-20)/2, 20, 20);

				pos = subClsDescs[i].bottom() + 4*MARGIN;
			}

			height = Math.max(height, pos - 4*MARGIN);

		}
	}

	private static class ArmorAbilityInfoTab extends Component {

		private RenderedTextBlock title;
		private RenderedTextBlock message;
		private RenderedTextBlock extra;   //능력 아래에 덧붙이는 글
		private RenderedTextBlock[] abilityDescs;
		private IconButton[] abilityInfos;

		public ArmorAbilityInfoTab(HeroClass cls){
			super();
			title = PixelScene.renderTextBlock(Messages.titleCase(Messages.get(WndHeroInfo.class, "abilities")), 9);
			title.hardlight(TITLE_COLOR);
			add(title);

			//모드: 마도사는 갑옷 능력이 하나로 정해져 있고, 대신 마법 둘을 더 익힘
			boolean magus = cls == HeroClass.MAGE && com.shatteredpixel.shatteredpixeldungeon.AnotherMode.drawAnother(cls);
			message = PixelScene.renderTextBlock(Messages.get(WndHeroInfo.class, magus ? "abilities_msg_magus" : "abilities_msg"), 6);
			add(message);
			if (magus){
				extra = PixelScene.renderTextBlock(Messages.get(WndHeroInfo.class, "abilities_spells"), 6);
				add(extra);
			}

			ArmorAbility[] abilities = cls.armorAbilities();

			abilityDescs = new RenderedTextBlock[abilities.length];
			abilityInfos = new IconButton[abilities.length];

			for (int i = 0; i < abilities.length; i++){
				abilityDescs[i] = PixelScene.renderTextBlock(abilities[i].shortDesc(), 6);
				int finalI = i;
				abilityInfos[i] = new IconButton( Icons.get(Icons.INFO) ){
					@Override
					protected void onClick() {
						Game.scene().addToFront(new WndInfoArmorAbility(cls, abilities[finalI]));
					}
				};
				add(abilityDescs[i]);
				add(abilityInfos[i]);
			}

		}

		@Override
		protected void layout() {
			super.layout();

			title.setPos((width-title.width())/2, MARGIN);
			message.maxWidth((int)width);
			message.setPos(0, title.bottom()+4*MARGIN);

			float pos = message.bottom()+4*MARGIN;

			for (int i = 0; i < abilityDescs.length; i++){
				abilityDescs[i].maxWidth((int)width - 20);
				abilityDescs[i].setPos(0, pos);

				abilityInfos[i].setRect(width-20, abilityDescs[i].top() + (abilityDescs[i].height()-20)/2, 20, 20);

				pos = abilityDescs[i].bottom() + 4*MARGIN;
			}

			if (extra != null){
				extra.maxWidth((int)width);
				extra.setPos(0, pos);
				pos = extra.bottom() + 4*MARGIN;
			}

			height = Math.max(height, pos - 4*MARGIN);

		}
	}

}
